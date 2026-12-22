# Copyright 2026 Blanco Martín y Asociados SpA (https://www.bmya.cl)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import re

from odoo import api, fields, models


class Website(models.Model):
    _inherit = 'website'

    sitemap_excluded_paths = fields.Text(
        string='Sitemap Excluded Paths',
        help='One path or prefix per line, for example /shop or /forum. Any URL equal '
        'to a line, or starting with it followed by "/" or "?", is left out of '
        'sitemap.xml. Lines starting with # are ignored.',
    )
    sitemap_exclude_robots_disallowed = fields.Boolean(
        string='Also Exclude What robots.txt Blocks',
        help='Leave out of sitemap.xml the URLs that the robots.txt of this website '
        'disallows for User-agent: *.',
    )

    def write(self, vals):
        res = super().write(vals)
        if {'sitemap_excluded_paths', 'sitemap_exclude_robots_disallowed', 'robots_txt'} & vals.keys():
            self._sitemap_clear_cache()
        return res

    def _sitemap_clear_cache(self):
        """Drop the cached /sitemap-<website>-*.xml so the next request rebuilds it."""
        domain = ['|'] * (len(self) - 1)
        for website in self:
            domain.append(('url', '=like', f'/sitemap-{website.id}-%'))
        self.env['ir.attachment'].sudo().search(
            [('type', '=', 'binary'), *domain],
        ).unlink()

    def _sitemap_exclusion_enabled(self):
        self.ensure_one()
        return bool(self._sitemap_excluded_prefixes() or self.sitemap_exclude_robots_disallowed)

    def _sitemap_excluded_prefixes(self):
        self.ensure_one()
        prefixes = []
        for line in (self.sitemap_excluded_paths or '').splitlines():
            path = line.strip()
            if not path or path.startswith('#'):
                continue
            if not path.startswith('/'):
                path = '/' + path
            if path != '/':
                path = path.rstrip('/')
            prefixes.append(path)
        return prefixes

    @api.model
    def _sitemap_path_is_excluded(self, url, prefixes):
        return any(
            url == prefix or url.startswith((prefix + '/', prefix + '?'))
            for prefix in prefixes
        )

    @api.model
    def _sitemap_robots_rules(self, robots_txt):
        """Allow/Disallow rules that apply to ``User-agent: *``.

        :returns: list of ``(allow, length, regex)``
        """
        rules = []
        agents, in_rules = [], False
        for line in (robots_txt or '').splitlines():
            line = line.split('#', 1)[0].strip()
            if ':' not in line:
                continue
            key, value = (part.strip() for part in line.split(':', 1))
            key = key.lower()
            if key == 'user-agent':
                if in_rules:
                    agents, in_rules = [], False
                agents.append(value.lower())
            elif key in ('allow', 'disallow'):
                in_rules = True
                if '*' not in agents or not value:
                    continue
                pattern = re.escape(value).replace(r'\*', '.*')
                if pattern.endswith(r'\$'):
                    pattern = pattern[:-2] + '$'
                rules.append((key == 'allow', len(value), re.compile(pattern)))
        return rules

    @api.model
    def _sitemap_robots_allows(self, url, rules):
        """Google semantics: the longest matching rule wins, Allow on a tie."""
        best = None
        for allow, length, regex in rules:
            if regex.match(url) and (best is None or (length, allow) > best):
                best = (length, allow)
        return best is None or best[1]

    def _enumerate_pages(self, query_string=None, force=False, **kwargs):
        pages = super()._enumerate_pages(query_string=query_string, force=force, **kwargs)
        if not self.env.context.get('sitemap_exclude'):
            return pages
        prefixes = self._sitemap_excluded_prefixes()
        rules = self.sitemap_exclude_robots_disallowed and self._sitemap_robots_rules(
            self.env.context.get('sitemap_robots_txt'),
        )
        return (
            page for page in pages
            if not self._sitemap_path_is_excluded(page['loc'], prefixes)
            and (not rules or self._sitemap_robots_allows(page['loc'], rules))
        )
