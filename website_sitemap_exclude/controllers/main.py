# Copyright 2026 Blanco Martín y Asociados SpA (https://www.bmya.cl)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import http
from odoo.http import request

from odoo.addons.website.controllers.main import Website


class WebsiteSitemapExclude(Website):

    @http.route()
    def sitemap_xml_index(self, **kwargs):
        """Flag the enumeration so that only the sitemap applies the exclusions.

        ``_enumerate_pages`` also feeds the link autocompletion of the editor,
        which must keep offering the excluded pages.
        """
        website = request.website
        if website._sitemap_exclusion_enabled():
            ctx = {'sitemap_exclude': True}
            if website.sitemap_exclude_robots_disallowed:
                ctx['sitemap_robots_txt'] = self._sitemap_robots_txt()
            request.website = website.with_context(**ctx)
        return super().sitemap_xml_index(**kwargs)

    def _sitemap_robots_txt(self):
        """The robots.txt this website serves on the current domain."""
        content = self.robots().render()
        if isinstance(content, bytes):
            content = content.decode()
        return content
