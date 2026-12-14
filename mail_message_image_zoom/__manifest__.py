{
    'name': 'Mail Message Image Zoom',
    'summary': 'Permite hacer clic en las imágenes insertadas en el cuerpo de los mensajes '
               'y notas del chatter para abrirlas en el visor de Odoo con zoom, rotación y descarga.',
    'author': 'Blanco Martín y Asociados SpA',
    'website': 'https://www.bmya.cl',
    'category': 'Productivity/Discuss',
    'version': '20.0.1.0.0',
    'license': 'LGPL-3',
    'depends': ['mail'],
    'assets': {
        'web.assets_backend': [
            'mail_message_image_zoom/static/src/**/*',
        ],
        'web.assets_unit_tests': [
            'mail_message_image_zoom/static/tests/**/*',
        ],
    },
    'installable': True,
    'application': False,
}
