from odoo.tests import Form, TransactionCase


class TestResPartnerBank(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env['res.partner'].create({'name': 'Proveedor CL'})
        cls.journal = cls.env['account.journal'].create({
            'name': 'Banco CL',
            'code': 'BCL',
            'type': 'bank',
        })

    def test_account_type_default(self):
        bank = self.env['res.partner.bank'].create({
            'account_number': '000123456789',
            'partner_id': self.partner.id,
        })
        self.assertEqual(bank.l10n_cl_account_type, '3')

    def test_form_shows_chilean_fields(self):
        view = self.env.ref('base.view_partner_bank_form')
        bank_model = self.env['res.partner.bank'].with_context(default_partner_id=self.partner.id)
        with Form(bank_model, view=view) as bank_form:
            bank_form.account_number = '000987654321'
            bank_form.l10n_cl_account_type = '2'
            bank_form.bmya_preferred_payment_journal_id = self.journal
        bank = bank_form.record
        self.assertEqual(bank.l10n_cl_account_type, '2')
        self.assertEqual(bank.bmya_preferred_payment_journal_id, self.journal)
