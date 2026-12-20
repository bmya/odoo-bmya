# Copyright 2026 Blanco Martín y Asociados SpA (https://www.bmya.cl)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from lxml import etree

from odoo.tests import HttpCase, tagged

NS = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
PATHS = ['/excl', '/excl/sub', '/excluded', '/keep', '/keep/private', '/keep/doc.pdf']


@tagged('post_install', '-at_install')
class TestSitemapExclude(HttpCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.website = cls.env['website'].get_current_website()
        cls.website.domain = False
        cls.other = cls.env['website'].create({
            'name': 'Other website',
            'domain': f'http://localhost:{cls.http_port()}',
        })
        for website in cls.website | cls.other:
            for path in PATHS:
                cls.env['website.page'].create({
                    'name': path,
                    'url': path,
                    'type': 'qweb',
                    'arch': '<t t-call="website.layout"><div/></t>',
                    'website_id': website.id,
                    'is_published': True,
                })

    def _sitemap(self, host='127.0.0.1'):
        response = self.url_open(f'http://{host}:{self.http_port()}/sitemap.xml')
        self.assertEqual(response.status_code, 200)
        root = etree.fromstring(response.content)
        return {
            loc.text.split(f':{self.http_port()}', 1)[1]
            for loc in root.findall('.//sm:loc', NS)
        }

    def _other_sitemap(self):
        return self._sitemap(host='localhost')

    def test_no_configuration(self):
        self.assertTrue(set(PATHS) <= self._sitemap())

    def test_excluded_paths(self):
        self.website.sitemap_excluded_paths = 'excl/\n\n# /keep\n  /keep/private  '
        locs = self._sitemap()
        self.assertFalse({'/excl', '/excl/sub', '/keep/private'} & locs)
        # Same prefix, but not a path boundary.
        self.assertTrue({'/excluded', '/keep', '/keep/doc.pdf'} <= locs)
        # The other website is not affected.
        self.assertTrue(set(PATHS) <= self._other_sitemap())

    def test_per_website(self):
        self.other.sitemap_excluded_paths = '/keep'
        self.assertTrue(set(PATHS) <= self._sitemap())
        locs = self._other_sitemap()
        self.assertFalse({'/keep', '/keep/private', '/keep/doc.pdf'} & locs)
        self.assertTrue({'/excl', '/excl/sub', '/excluded'} <= locs)

    def test_cache_cleared_on_change(self):
        self.assertIn('/keep', self._sitemap())
        self.website.sitemap_excluded_paths = '/keep'
        self.assertNotIn('/keep', self._sitemap())
        self.website.sitemap_excluded_paths = False
        self.assertIn('/keep', self._sitemap())

    def test_robots_disallowed(self):
        self.website.robots_txt = (
            'User-agent: *\nDisallow: /keep\nAllow: /keep/doc\n\n'
            'User-agent: Googlebot\nDisallow: /excluded\n'
        )
        self.assertIn('/keep', self._sitemap())
        self.website.sitemap_exclude_robots_disallowed = True
        locs = self._sitemap()
        self.assertFalse({'/keep', '/keep/private'} & locs)
        # Allow: /keep/doc is longer than Disallow: /keep.
        self.assertIn('/keep/doc.pdf', locs)
        # Only the User-agent: * group counts.
        self.assertTrue({'/excl', '/excl/sub', '/excluded'} <= locs)

    def test_robots_rules(self):
        Website = self.env['website']
        rules = Website._sitemap_robots_rules(
            'User-agent: *\nDisallow: /shop\nAllow: /shop/category\nDisallow:\n'
            'Disallow: /*.pdf$  # documents\n',
        )
        self.assertFalse(Website._sitemap_robots_allows('/shop', rules))
        self.assertFalse(Website._sitemap_robots_allows('/shopping', rules))
        self.assertTrue(Website._sitemap_robots_allows('/shop/category/x', rules))
        self.assertTrue(Website._sitemap_robots_allows('/blog', rules))
        self.assertFalse(Website._sitemap_robots_allows('/blog/a.pdf', rules))
        self.assertTrue(Website._sitemap_robots_allows('/blog/a.pdfx', rules))

    def test_link_autocomplete_unaffected(self):
        self.website.sitemap_excluded_paths = '/keep'
        locs = {page['loc'] for page in self.website._enumerate_pages(query_string='/keep')}
        self.assertIn('/keep', locs)

    def test_settings(self):
        self.env['res.config.settings'].create({
            'website_id': self.other.id,
            'sitemap_excluded_paths': '/shop',
            'sitemap_exclude_robots_disallowed': True,
        }).execute()
        self.assertEqual(self.other.sitemap_excluded_paths, '/shop')
        self.assertTrue(self.other.sitemap_exclude_robots_disallowed)
        self.assertFalse(self.website.sitemap_excluded_paths)
