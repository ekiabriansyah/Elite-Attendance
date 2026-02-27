# -*- coding: utf-8 -*-

{
    'name': 'Odoo Work Time',
    'author': 'Eki',
    'company': 'mirae eki',
    'maintainer': 'mirae eki',
    'website': 'https://eki.in',
    'summary': '''The module offers work time configuration
                  inside Odoo HRMS Standard flow.''',
    'description': 'working HR Attendance.',
    'depends': ['base', 'hr_attendance'],
    'category': 'Human Resources',
    'data': [
        'security/ir.model.access.csv',
        'security/hr_working_hours_security.xml',
        'data/sequence.xml',
        'data/cron_data.xml',
        'views/view_time_work.xml',
        'views/forget_in_or_out.xml',
    ],
    'version': '16.0.0.0',
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
