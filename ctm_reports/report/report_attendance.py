
from re import A
from odoo import _, api, fields, models
from odoo.exceptions import UserError
from datetime import datetime, timedelta
from odoo.exceptions import UserError
import numpy as np

class ReportStockCard(models.AbstractModel):
    _name = 'report.ctm_reports.attendance_employee_report'

    @api.model
    def _get_report_values(self, docids, data=None):
        condition_location = []
        from_date = data['form']['from_date']
        start_date = datetime.strptime(from_date, '%Y-%m-%d').date()
        to_date = data['form']['to_date']
        end_date = datetime.strptime(to_date, '%Y-%m-%d').date()
        employee_ids = data['form']['employee_ids']
        emp = self.env['hr.employee'].sudo()
        att = self.env['hr.attendance'].sudo()

        print('============= employee_ids',employee_ids )
        print('============= att',att )

        fil_emp = att.search([
            ('employee_id', '=', employee_ids),
            ('check_in', '>=', start_date),
            ('check_out', '<=', end_date)
        ])

        print('============= fil_emp',fil_emp )

        p = float((end_date).strftime('%d'))
        if p < 31:
            day = np.busday_count( start_date, end_date )
        else:
            tam_days = np.busday_count( start_date, end_date )
            day = tam_days + 1

        return{
            'start_date' : start_date,
            'end_date': end_date,
            'work' : day,
            'employee': fil_emp,
        }