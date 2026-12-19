# Copyright 2026 - TODAY, Marcel Savegnago <marcel.savegnago@escodoo.com.br>
# Copyright 2026 Blanco Martín y Asociados SpA (https://www.bmya.cl)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    'name': 'Website llms.txt',
    'version': '19.0.1.0.0',
    'category': 'Website/Website',
    'summary': 'Publica en /llms.txt un contenido configurable por sitio web.',
    'website': 'https://www.bmya.cl',
    'author': 'Escodoo, Odoo Community Association (OCA), Blanco Martín y Asociados SpA',
    'maintainers': ['marcelsavegnago'],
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
