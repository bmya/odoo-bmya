from odoo import http

from odoo.addons.account.controllers.download_docs import AccountDocumentDownloadController


class AccountDocumentDownloadBatchController(AccountDocumentDownloadController):
    @http.route()
    def download_invoice_documents_filetype(self, invoices, filetype, allow_fallback=True):
        if allow_fallback and filetype in ("pdf", "all") and len(invoices) > 1:
            invoices.check_access("read")
            invoices.line_ids.check_access("read")
            invoices = invoices._with_batched_proformas()
        return super().download_invoice_documents_filetype(invoices, filetype, allow_fallback=allow_fallback)
