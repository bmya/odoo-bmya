from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    def _default_country(self):
        try:
            return self.env.user.company_id.country_id or False
        except Exception:
            return False

    country_id = fields.Many2one("res.country", default=_default_country)
    state_id = fields.Many2one("res.country.state", compute='_change_state_province', store=True, readonly=False,
                               string='Ubication', domain="[('country_id', '=', country_id), ('type', '=', 'normal')]")
    real_city = fields.Char(compute='_change_real_city_province', string='City.')
    city = fields.Char(compute='_change_city_province', string='City', store=True, readonly=False)
    country_code = fields.Char(related='country_id.code', string='Country ID')
    company_country_code = fields.Char(compute='_get_company_country_code', string='Country-ID')

    @api.depends('country_id', 'company_id')
    def _get_company_country_code(self):
        for record in self:
            if record.company_id.country_id.code == 'CL' or self.env.company.country_id.code == 'CL':
                record.company_country_code = 'CL'
            else:
                record.company_country_code = ''

    @api.depends('country_id', 'state_id', 'city_id')
    def _change_real_city_province(self):
        for record in self:
            if record.country_id != record.env.ref('base.cl'):
                record.real_city = False
            if record.state_id == record.env.ref('base.state_cl_13'):
                record.real_city = 'Santiago'
            else:
                record.real_city = record.city_id.name

    @api.depends('country_id', 'city_id')
    def _change_city_province(self):
        for record in self:
            if record.country_id != record.env.ref('base.cl'):
                continue
            # Without a commune, keep the city that was typed or imported
            record.city = record.city_id.name or record.city

    @api.depends('country_id', 'city_id')
    def _change_state_province(self):
        for record in self:
            if record.country_id != record.env.ref('base.cl'):
                continue
            if record.city_id.state_id:
                record.state_id = record.city_id.state_id
            elif record.state_id.country_id != record.country_id:
                # Without a commune, keep the region unless it belongs to another country
                record.state_id = False

    @api.model
    def _l10n_cl_fill_missing_city(self):
        """Fill the empty city and region of Chilean partners that already have a commune.

        base_address_extended copies city_id to city only through an onchange, and the columns
        already exist when this module is installed, so Odoo does not compute them. The DTE
        templates read city, never city_id.
        """
        partners = self.with_context(active_test=False).search([
            ('country_id', '=', self.env.ref('base.cl').id),
            ('city_id', '!=', False),
            '|', ('city', 'in', (False, '')), ('state_id', '=', False),
        ])
        for city, group in partners.grouped('city_id').items():
            # _update_address does not propagate to the parent nor to the child contacts
            group.filtered(lambda p: not p.city)._update_address({'city': city.name})
            if city.state_id:
                group.filtered(lambda p: not p.state_id)._update_address({'state_id': city.state_id.id})
