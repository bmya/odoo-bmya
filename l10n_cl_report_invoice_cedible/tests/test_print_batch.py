import io
import zipfile
from unittest.mock import patch

from odoo.tests import HttpCase, tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.addons.l10n_cl_report_invoice_cedible.models import account_move


@tagged("post_install", "-at_install")
class TestPrintBatch(AccountTestInvoicingCommon, HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.invoices = cls.env["account.move"].union(
            *(cls.init_invoice("out_invoice", amounts=[100 * i], post=True) for i in range(1, 6))
        )

    def _download(self, invoices, filetype="pdf"):
        """Download as the user does and return the response and the ids of each render."""
        report_class = self.env.registry["ir.actions.report"]
        original = report_class._pre_render_qweb_pdf
        rendered = []

        def _pre_render_qweb_pdf(report, report_ref, res_ids=None, data=None):
            rendered.append(list(res_ids))
            return original(report, report_ref, res_ids=res_ids, data=data)

        self.authenticate(self.env.user.login, self.env.user.login)
        ids = ",".join(map(str, invoices.ids))
        with patch.object(report_class, "_pre_render_qweb_pdf", _pre_render_qweb_pdf):
            response = self.url_open(f"/account/download_invoice_documents/{ids}/{filetype}")
        self.assertEqual(response.status_code, 200)
        return response, rendered

    def _files(self, response):
        with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
            return {name: archive.read(name) for name in archive.namelist()}

    def _store_pdf(self, invoice, content):
        self.env["ir.attachment"].create(
            {
                "name": "guardado.pdf",
                "raw": content,
                "mimetype": "application/pdf",
                "res_model": "account.move",
                "res_id": invoice.id,
                "res_field": "invoice_pdf_report_file",
            }
        )
        invoice.invalidate_recordset(["invoice_pdf_report_id", "invoice_pdf_report_file"])

    def test_one_render_for_all(self):
        for filetype in ("pdf", "all"):
            with self.subTest(filetype=filetype):
                response, rendered = self._download(self.invoices, filetype)
                self.assertEqual(rendered, [self.invoices.ids])
                files = self._files(response)
                self.assertEqual(len(files), 5)
                for invoice in self.invoices:
                    content = files[invoice._get_invoice_proforma_pdf_report_filename()]
                    self.assertIn(invoice.name.encode(), content)
                    for other in self.invoices - invoice:
                        self.assertNotIn(other.name.encode(), content)

    def test_batch_size(self):
        with patch.object(account_move, "PROFORMA_BATCH_SIZE", 2):
            response, rendered = self._download(self.invoices)
        ids = self.invoices.ids
        self.assertEqual(rendered, [ids[:2], ids[2:4], ids[4:]])
        self.assertEqual(len(self._files(response)), 5)

    def test_stored_pdf_is_not_rendered(self):
        self._store_pdf(self.invoices[0], b"%PDF guardado")
        response, rendered = self._download(self.invoices)
        self.assertEqual(rendered, [self.invoices[1:].ids])
        self.assertEqual(self._files(response)["guardado.pdf"], b"%PDF guardado")

    def test_single_invoice_is_unchanged(self):
        response, rendered = self._download(self.invoices[0])
        self.assertEqual(rendered, [self.invoices[0].ids])
        self.assertIn(self.invoices[0].name.encode(), response.content)

    def test_unsplittable_report_falls_back_one_by_one(self):
        report_class = self.env.registry["ir.actions.report"]
        original = report_class._get_splitted_report

        def _get_splitted_report(report, report_ref, content, report_type):
            by_id = original(report, report_ref, content, report_type)
            return by_id if len(by_id) == 1 else {False: b"todas juntas"}

        with patch.object(report_class, "_get_splitted_report", _get_splitted_report):
            response, rendered = self._download(self.invoices[:2])
        self.assertEqual(rendered, [self.invoices[:2].ids, self.invoices[0].ids, self.invoices[1].ids])
        self.assertNotIn(b"todas juntas", self._files(response).values())
