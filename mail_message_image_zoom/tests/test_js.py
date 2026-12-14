import odoo

from odoo.addons.web.tests.test_js import unit_test_error_checker


class TestMailMessageImageZoomJs(odoo.tests.HttpCase):
    def test_mail_message_image_zoom(self):
        self.browser_js(
            "/web/tests?headless&loglevel=2&preset=desktop&timeout=15000"
            "&filter=@mail_message_image_zoom",
            "",
            "",
            login="admin",
            timeout=900,
            success_signal="[HOOT] Test suite succeeded",
            error_checker=unit_test_error_checker,
        )
