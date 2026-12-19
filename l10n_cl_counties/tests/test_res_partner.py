from odoo.tests.common import TransactionCase


class TestResPartnerCounties(TransactionCase):
    """Tests for Chilean counties integration in res.partner"""

    def setUp(self):
        super().setUp()
        # Set up Chilean company
        self.company_cl = self.env.user.company_id
        self.company_cl.country_id = self.env.ref('base.cl')

        # Get Chilean regions and cities
        self.region_metropolitana = self.env.ref('base.state_cl_13')  # RM
        self.region_valparaiso = self.env.ref('base.state_cl_05')     # V

        # Find Chilean cities/counties
        self.santiago = self.env['res.city'].search([
            ('name', '=', 'Santiago'),
            ('state_id', '=', self.region_metropolitana.id)
        ], limit=1)

        self.valparaiso = self.env['res.city'].search([
            ('name', '=', 'Valparaíso'),
            ('state_id', '=', self.region_valparaiso.id)
        ], limit=1)

    def test_partner_default_country_chile(self):
        """Test that new partners get Chile as default country"""
        partner = self.env['res.partner'].create({
            'name': 'Test Partner CL',
        })
        self.assertEqual(
            partner.country_id,
            self.env.ref('base.cl'),
            "Default country should be Chile"
        )

    def test_city_updates_state_and_city_name(self):
        """Test that selecting city_id updates state_id and city name"""
        partner = self.env['res.partner'].create({
            'name': 'Test Partner Santiago',
            'country_id': self.env.ref('base.cl').id,
            'city_id': self.santiago.id,
        })

        self.assertEqual(
            partner.state_id,
            self.region_metropolitana,
            "State should be automatically set from city_id"
        )
        self.assertEqual(
            partner.city,
            'Santiago',
            "City name should match city_id name"
        )

    def test_real_city_for_santiago(self):
        """Test that Santiago region shows 'Santiago' as real_city"""
        partner = self.env['res.partner'].create({
            'name': 'Test Santiago',
            'country_id': self.env.ref('base.cl').id,
            'city_id': self.santiago.id,
        })

        self.assertEqual(
            partner.real_city,
            'Santiago',
            "Real city for Santiago region should be 'Santiago'"
        )

    def test_real_city_for_other_regions(self):
        """Test that other regions use city_id.name as real_city"""
        if not self.valparaiso:
            self.skipTest("Valparaíso city not found in database")

        partner = self.env['res.partner'].create({
            'name': 'Test Valparaíso',
            'country_id': self.env.ref('base.cl').id,
            'city_id': self.valparaiso.id,
        })

        self.assertEqual(
            partner.real_city,
            self.valparaiso.name,
            "Real city should match city_id name for non-Santiago regions"
        )

    def test_non_chile_partner_no_automatic_state(self):
        """Test that non-Chilean partners don't get automatic state/city updates"""
        partner = self.env['res.partner'].create({
            'name': 'Test Foreign',
            'country_id': self.env.ref('base.us').id,
        })

        self.assertFalse(
            partner.real_city,
            "Non-Chilean partner should not have real_city set"
        )

    def test_company_country_code_cl(self):
        """Test company_country_code is 'CL' for Chilean partners"""
        partner = self.env['res.partner'].create({
            'name': 'Test CL Code',
            'country_id': self.env.ref('base.cl').id,
            'company_id': self.company_cl.id,
        })

        self.assertEqual(
            partner.company_country_code,
            'CL',
            "Company country code should be 'CL' for Chilean partners"
        )

    def test_typed_city_survives_without_commune(self):
        """A typed city is kept when the country becomes Chile and no city_id is set"""
        partner = self.env['res.partner'].create({
            'name': 'Test Typed City',
            'country_id': self.env.ref('base.us').id,
            'city': 'Las Condes',
        })
        partner.country_id = self.env.ref('base.cl')
        self.assertEqual(partner.city, 'Las Condes')

        partner.city_id = self.santiago
        self.assertEqual(partner.city, 'Santiago', "The commune still sets the city")

    def test_foreign_partner_does_not_stop_the_batch(self):
        """Chilean partners get their city even when computed along with foreign ones"""
        foreign, chilean = partners = self.env['res.partner'].create([
            {'name': 'Foreign', 'country_id': self.env.ref('base.us').id, 'city': 'New York'},
            {'name': 'Chilean', 'country_id': self.env.ref('base.cl').id},
        ])
        partners.city_id = self.santiago
        self.assertEqual(foreign.city, 'New York')
        self.assertFalse(foreign.state_id)
        self.assertEqual(chilean.city, 'Santiago')
        self.assertEqual(chilean.state_id, self.region_metropolitana)

    def test_region_without_commune(self):
        """Without city_id the Chilean region is kept, and a foreign one is dropped"""
        partner = self.env['res.partner'].create({
            'name': 'Region Only',
            'country_id': self.env.ref('base.cl').id,
            'city_id': self.santiago.id,
        })
        partner.flush_recordset()
        partner.city_id = False
        self.assertEqual(partner.state_id, self.region_metropolitana)

        foreign = self.env['res.partner'].create({
            'name': 'From New York',
            'country_id': self.env.ref('base.us').id,
            'state_id': self.env.ref('base.state_us_27').id,
        })
        foreign.country_id = self.env.ref('base.cl')
        self.assertFalse(foreign.state_id)

    def test_fill_missing_city(self):
        """Existing partners with a commune get only what they are missing"""
        vals = {'country_id': self.env.ref('base.cl').id, 'city_id': self.santiago.id}
        empty, typed, archived, child = partners = self.env['res.partner'].create([
            {'name': 'Empty', **vals},
            {'name': 'Typed', **vals},
            {'name': 'Archived', 'active': False, **vals},
            {'name': 'Child', **vals},
        ])
        child.parent_id = empty
        partners.flush_recordset()
        self.env.cr.execute(
            "UPDATE res_partner SET city = NULL, state_id = NULL WHERE id IN %s", [tuple(partners.ids)])
        self.env.cr.execute(
            "UPDATE res_partner SET city = 'Typed city' WHERE id IN %s", [(typed.id, child.id)])
        partners.invalidate_recordset()

        self.env['res.partner']._l10n_cl_fill_missing_city()

        self.assertEqual(empty.city, 'Santiago')
        self.assertEqual(archived.city, 'Santiago')
        self.assertEqual(typed.city, 'Typed city')
        self.assertEqual(child.city, 'Typed city', "Filling the parent must not overwrite its contacts")
        self.assertEqual(partners.state_id, self.region_metropolitana)
