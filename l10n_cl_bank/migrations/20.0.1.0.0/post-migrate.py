from odoo.upgrade import util


def migrate(cr, version):
    # The 19.0 view anchored on currency_id, which the 20.0 bank account form no
    # longer has, so the upgrade disabled it. The view now anchors on
    # holder_name: turn it back on through the ORM so its arch is checked.
    view_id = util.ref(cr, 'l10n_cl_bank.view_res_partner_bank_bmya_form')
    if view_id:
        env = util.env(cr)
        env['ir.ui.view'].browse(view_id).active = True
