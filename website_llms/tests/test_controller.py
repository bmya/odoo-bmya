# Copyright 2026 - TODAY, Marcel Savegnago <marcel.savegnago@escodoo.com.br>
# Copyright 2026 Blanco Martín y Asociados SpA (https://www.bmya.cl)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo.tests import HttpCase, tagged

CONTENT = '# Compañía — Información para LLMs\n\n- Nosotros: https://example.com/aboutus'


@tagged('post_install', '-at_install')
class TestLlmsTxtController(HttpCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.website = cls.env['website'].get_current_website()
        cls.website.domain = False
        cls.website.llms_txt_content = False

    def test_configured_content(self):
        self.website.llms_txt_content = CONTENT
        response = self.url_open('/llms.txt')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['Content-Type'], 'text/plain; charset=utf-8')
        self.assertEqual(response.content.decode('utf-8'), CONTENT + '\n')
        # The response may set the session cookie: shared caches must not store it.
        self.assertNotIn('public', response.headers.get('Cache-Control', ''))

    def test_empty_content(self):
        for content in (False, '', '  \n\t '):
            with self.subTest(content=content):
                self.website.llms_txt_content = content
                self.assertEqual(self.url_open('/llms.txt').status_code, 404)

    def test_no_language_redirect(self):
        """A visitor in a non default language gets the file, not a redirect to /<lang>/llms.txt."""
        lang = self.env['res.lang']._activate_lang('fr_FR')
        self.website.language_ids |= lang
        self.website.llms_txt_content = CONTENT
        headers = {'Accept-Language': 'fr-FR,fr;q=0.9'}
        # Control: a regular page does redirect with the same headers.
        response = self.url_open('/', headers=headers, allow_redirects=False)
        self.assertIn(response.status_code, (302, 303))
        response = self.url_open('/llms.txt', headers=headers, allow_redirects=False)
        self.assertEqual(response.status_code, 200)

    def test_content_per_website(self):
        other = self.env['website'].create({'name': 'Other website'})
        self.website.llms_txt_content = 'first'
        other.llms_txt_content = 'second'
        self.assertEqual(self.url_open('/llms.txt').text, 'first\n')
        # Switch website the way the editor's website selector does.
        self.authenticate('admin', 'admin')
        self.url_open(f'/website/force/{other.id}')
        self.assertEqual(self.url_open('/llms.txt').text, 'second\n')

    def test_settings(self):
        other = self.env['website'].create({'name': 'Other website'})
        self.env['res.config.settings'].create({
            'website_id': other.id,
            'llms_txt_content': CONTENT,
        }).execute()
        self.assertEqual(other.llms_txt_content, CONTENT)
        self.assertFalse(self.website.llms_txt_content)

    def test_robots_allows_llms_txt(self):
        self.website.robots_txt = 'Disallow: /'
        lines = self.url_open('/robots.txt').text.splitlines()
        self.assertIn('Allow: /llms.txt', lines)
        self.assertIn('Disallow: /', lines)
