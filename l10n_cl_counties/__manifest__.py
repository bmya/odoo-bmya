{
    "name": "Chile Localization Regions, Cities and Counties",
    "version": "20.0.1.0.1",
    "summary": "Agrega un campo de selección basado en el campo oficial city_id a los clientes/proveedores para disponer de las comunas de Chile. Es compatible con l10n_cl y con l10n_cl_edi (facturación electrónica oficial) porque copia el valor de la comuna al campo city.",
    "author": "Blanco Martín y Asociados SpA",
    'license': "LGPL-3",
    "website": "https://www.bmya.cl",
    "category": "Localization/Geopolitical Distribution",
    "depends": [
        "l10n_cl",
        "base_address_extended",
    ],
    "data": [
        "views/res_partner_view.xml",
        "views/res_company_view.xml",
    ],
    "post_init_hook": "post_init_hook",
    "installable": True,
}
