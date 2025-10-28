# -*- coding: utf-8 -*-
{
    'name': "POS Flocash Terminal Integration",
    "version": "18.0.1.0.0",
    'summary': "Integrate POS with Flocash Tap2Phone Terminal",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Point of Sale',

    # any module necessary for this one to work correctly
    'depends': ['base', 'point_of_sale'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/payemnt_transaction_view.xml',
        'views/payment_method_form.xml',
        'views/pos_order_form.xml',
    ],
    "assets": {
        "point_of_sale._assets_pos": ["pos_flocash_terminal/static/src/**/*"],
    },
    "installable": True,
    "auto_install": True,
    "license": "LGPL-3",
}
