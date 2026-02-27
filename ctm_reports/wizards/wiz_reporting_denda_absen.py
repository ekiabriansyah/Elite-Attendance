
from odoo import api,models,fields,_
from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta
import numpy as np
from collections import Counter

class WizCraftMoney(models.TransientModel):
    _name = 'wiz.craft.money'

    from_date = fields.Date("From Date")
    to_date = fields.Date("To Date")
    employee_ids = fields.Many2many(comodel_name='hr.employee', string="Employee")
    # staff = fields.Selection([('staff', 'Staff'), ('non_staff', 'Non Staff'), ('all', 'All')],
    #                          required=True, default="all")
    all_employee = fields.Boolean(string='All Employee',)

    @api.onchange('all_employee', 'staff')
    def _onchange_all_product(self):
        if self.all_employee:
            employee_ids = self.env['hr.employee'].search([]).ids
            self.employee_ids = [(6,0, employee_ids)]
        else:
            self.employee_ids = False
    
    def generate_pdf(self):
        active_ids = self.env.context.get('active_ids', [])
        datas = {
             'ids': active_ids,
             'model': self._name,
             'form': self.read()[0]
        }
        
        return self.env.ref('ctm_reports.denda_absen_report_action').report_action([], data=datas)
    

    def generate_excel(self):
        active_ids = self.env.context.get('active_ids', [])
        datas = {
             'ids': active_ids,
             'model': self._name,
             'form': self.read()[0]
        }
        
        return self.env.ref('ctm_reports.denda_absen_report_action_xls').report_action([], data=datas)
























        # elif self.name == '8':
        #     date_from = date.today().replace(month=8, day=1)
        #     date_to = date_from+ relativedelta(months=+1, day=1, days=-1)
        #     p = float((date_to).strftime('%d'))
        #     if p < 31:
        #         day = np.busday_count( date_from, date_to )
        #     else:
        #         tam_days = np.busday_count( date_from, date_to )
        #         day = tam_days + 1
            
        #     attendance = self.env['hr.attendance'].search([('check_in', '>=', date_from), ('check_in', '<=', date_to)])
        #     for att in attendance:
        #         employee = att.employee_id, "%s", float((att.check_in + timedelta(hours=7)).strftime('%H.%M'))
        #         if employee[2] <= 8.00:
        #             emp_count = self.env['hr.attendance'].search_count([('employee_id', '=', employee[0].id),
        #                                                                 ('check_in', '>=', date_from), ('check_in', '<=', date_to)])
        #             emp = self.env['hr.employee'].search([('id', '=', employee[0].id)])
        #             self.date_from = date_from
        #             self.date_to = date_to
        #             # self.employee_ids = [(6,0, employee[0].ids)]
        #             print("F", emp.name, "====", employee[2])
        #             print("S", emp_count)