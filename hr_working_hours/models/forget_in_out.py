
from odoo import api, fields, models, _
from datetime import datetime, time, date, timedelta
from odoo.exceptions import ValidationError

class ForgetInOrOut(models.Model):
    _name = "forget.in.out"
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Form Pengajuan Lupa Absen"

    def _get_employee_domain(self):
        employee = self.env['hr.employee'].search(
            [('user_id', '=', self.env.user.id)], limit=1)
        domain = [('id', '=', employee.id)]
        if self.env.user.has_group('hr.group_hr_user'):
            domain = []
        return domain

    name = fields.Char(readonly=True, default="/")
    employee_id = fields.Many2one("hr.employee", string="Warga", domain=_get_employee_domain, default=lambda self: self.env.user.employee_id, required=True)
    nsi = fields.Date("No Swipe In")
    state = fields.Selection([('draft', 'Draft'), ('to_approve', 'Waiting'), ('approve', 'Approve'), ('refuse', 'Refuse')], default='draft', tracking=True)
    work_schedule = fields.One2many(related='employee_id.resource_calendar_id.attendance_ids')

    def button_to_approve(self):
        for abs in self:
            # zk_finger = abs.env['hr.attendance'].search([('employee_id', '=', abs.employee_id.id)])
            # for zk in zk_finger:
            #     time_finger = zk.check_in.date()
                abs.write({'state': 'to_approve'})
                # return {}
    
    def button_approve(self):
        for rec in self:
            app = rec.env['ir.sequence'].next_by_code('sequence.approve.spl')
            if rec.name == "/":
                rec.name = app

            d = rec.nsi
            print('d', d)
            day_awal = rec.nsi.weekday()
            print('day_awal', day_awal)
            work = int(rec.work_schedule.filtered(lambda act: act.dayofweek == str(day_awal) and act.day_period == 'morning').hour_from - 7)
            work1 = int(rec.work_schedule.filtered(lambda act: act.dayofweek == str(day_awal) and act.day_period == 'afternoon').hour_to - 7)
            hour_morn = time(work)
            print('hour', hour_morn)
            hour_noon = time(work1)
            print('hour_noon', hour_noon)
            standar = datetime.combine(d, hour_morn)
            standar1 = datetime.combine(d, hour_noon)
            attendance = rec.env['hr.attendance']
            attendance.create({
                'employee_id': rec.employee_id.id,
                'check_in': standar,
                'check_out': standar1,
            })

        self.write({'state': 'approve'})
        return {}
    
    def button_refuse(self):
        for rec in self:
            rfs =rec.env['ir.sequence'].next_by_code('sequence.refuse.spl')
            if rec.name == "/":
                rec.name = rfs
            self.write({'state': 'refuse'})
            return {}
    