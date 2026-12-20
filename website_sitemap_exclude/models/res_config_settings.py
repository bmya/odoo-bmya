# Copyright 2026 Blanco Martín y Asociados SpA (https://www.bmya.cl)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    sitemap_excluded_paths = fields.Text(
        related='website_id.sitemap_excluded_paths',
        readonly=False,
    )
    sitemap_exclude_robots_disallowed = fields.Boolean(
        related='website_id.sitemap_exclude_robots_disallowed',
        readonly=False,
    )
