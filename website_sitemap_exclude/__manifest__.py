# Copyright 2026 Blanco Martín y Asociados SpA (https://www.bmya.cl)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    'name': 'Website Sitemap Exclude',
    'version': '20.0.1.0.0',
    'category': 'Website/Website',
    'summary': 'Excluye rutas configurables, por sitio web, del sitemap.xml.',
    'website': 'https://www.bmya.cl',
    'author': 'Blanco Martín y Asociados SpA',
    'license': 'AGPL-3',
    'depends': [
        'website',
    ],
    'data': [
        'views/res_config_settings_views.xml',
    ],
    'installable': True,
    'application': False,
}
