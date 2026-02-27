# -*- coding: utf-8 -*-
{
    'name': "Cluster",

    'summary': """ Modul untuk latihan technical Odoo """,

    'description': """
        Modul ini berfungsi untuk mempraktekan technical documentation pada website resmi odoo.com. Sebagian hal yang akan dipelajari adalah :
        - ORM
        - Berbagai View
        - Report
        - Wizard
        - Dll
    """,

    'author': "Eki Abriansyah",
    'website': "https://www.ekiabriansyah.co.id",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',
    'images': ['static/description/banner.png'],

    # any module necessary for this one to work correctly
    'depends': ['base', 'mail', 'hr', 'report_xlsx'],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/sequence_data.xml',
        # 'views/scheduler_data.xml',
        'views/views.xml',
        # 'views/partner_views.xml',
        # 'wizard/training_wizard_views.xml',
        'report/main_report.xml',
        'report/report_pembayaran.xml',
        'wizard/wiz_rep_pembayaran.xml',
        'wizard/wiz_rep_bukti_transfer.xml',
        'wizard/wiz_rep_inventory_barang.xml',
        'wizard/wiz_rep_alurkas.xml',
        'wizard/wiz_rep_saldo_kas.xml',
        # 'views/assets.xml',
        'views/menuitem_views.xml',
        # 'views/templates.xml',
        'views/xpath_views.xml',
        'data/sequence.xml',
        'data/cron_data.xml',
    ],
    
    'assets': {
        'web.assets_backend': [
            'hr_cluster/static/src/js/chatter_camera.js',
            'hr_cluster/static/src/xml/chatter_camera.xml',
        ],
    },

    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],

    'application': True,
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
}
