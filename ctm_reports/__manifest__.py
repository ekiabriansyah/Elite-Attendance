# -*- coding: utf-8 -*-

{
    'name': 'Custom Report HR',
    'author': 'Eki Abriansyah',
    'company': 'mirae Eki',
    'maintainer': 'mirae Eki',
    'website': 'https://eki.in',
    'summary': '''Module Custom Report HR''',
    'description': 'Custom Report HR.',
    'depends': ['hr','hr_attendance',],
    'category': 'Human Resources',
    'data': [
        'security/ir.model.access.csv',
        'report/main_report.xml',
        'report/report_attendance.xml',
        'report/report_denda_absen.xml',

        'wizards/wiz_reporting_attendace.xml',
        'wizards/wiz_reporting_denda_absen.xml',
    ],
    'version': '16.0.0.0',
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
