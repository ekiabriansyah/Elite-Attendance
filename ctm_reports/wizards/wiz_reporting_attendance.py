
from odoo import api,models,fields,_

class WizReportingAttendance(models.TransientModel):
    _name = 'wiz.reporting.attendance'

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
        
        return self.env.ref('ctm_reports.attendance_employee_report_action').report_action([], data=datas)
    

    def generate_excel(self):
        active_ids = self.env.context.get('active_ids', [])
        datas = {
             'ids': active_ids,
             'model': self._name,
             'form': self.read()[0]
        }
        
        return self.env.ref('ctm_reports.attendance_employee_report_action_xls').report_action([], data=datas)