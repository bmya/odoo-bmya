from odoo import models
from odoo.tools import split_every

# Invoices per wkhtmltopdf run. It loads the headers of the whole run on every page, so with a heavy
# logo a larger batch is slower per invoice (measured with 170 KB: 20 is the fastest).
PROFORMA_BATCH_SIZE = 20


class AccountMove(models.Model):
    _inherit = "account.move"

    def _with_batched_proformas(self):
        """Render in batches the PDF of the invoices that do not have a stored one.

        Odoo renders them one by one, launching wkhtmltopdf for each invoice, so printing a few dozen
        exceeds ``limit_time_real`` and the worker is killed.

        :return: the same invoices, with the contents in the context for ``_get_invoice_pdf_proforma``.
        """
        report = self.env["ir.actions.report"]
        contents = {}
        pending = self.filtered(lambda move: not move.invoice_pdf_report_id)
        # The company sets the layout and the paper format of the whole run.
        for moves in pending.grouped("company_id").values():
            for ids in split_every(PROFORMA_BATCH_SIZE, moves.ids):
                if len(ids) == 1:
                    continue
                streams, report_type = report._pre_render_qweb_pdf(
                    "account.account_invoices", list(ids), data={"proforma": True}
                )
                by_id = report._get_splitted_report("account.account_invoices", streams, report_type)
                # When the PDF cannot be split, its only key is False: those are rendered one by one.
                contents.update({move_id: by_id[move_id] for move_id in ids if move_id in by_id})
        return self.with_context(batched_proforma_contents=contents)

    def _get_invoice_pdf_proforma(self):
        self.ensure_one()
        content = self.env.context.get("batched_proforma_contents", {}).get(self.id)
        if content is None:
            return super()._get_invoice_pdf_proforma()
        return {
            "filename": self._get_invoice_proforma_pdf_report_filename(),
            "filetype": "pdf",
            "content": content,
        }
