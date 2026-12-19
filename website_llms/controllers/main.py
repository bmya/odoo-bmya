# Copyright 2026 - TODAY, Marcel Savegnago <marcel.savegnago@escodoo.com.br>
# Copyright 2026 Blanco Martín y Asociados SpA (https://www.bmya.cl)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import http
from odoo.http import request

from odoo.addons.website.controllers.main import Website


class LlmsTxtController(Website):

    @http.route(
        '/llms.txt',
        type='http',
        auth='public',
        website=True,
        multilang=False,
        sitemap=False,
        methods=['GET'],
    )
    def llms_txt(self, **kwargs):
        """Serve the content configured on the current website, or a 404 if there is none."""
        content = (request.website.llms_txt_content or '').strip()
        if not content:
            raise request.not_found()
        return request.make_response(content + '\n', headers=[
            ('Content-Type', 'text/plain; charset=utf-8'),
        ])

    def _get_allowed_robots_routes(self):
        return super()._get_allowed_robots_routes() + ['/llms.txt']
