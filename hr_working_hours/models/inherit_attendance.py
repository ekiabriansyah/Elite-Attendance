
from odoo import api, models, fields

from pytz import timezone
from odoo.tools.float_utils import float_split_str
from datetime import datetime, time, date, timedelta
from dateutil.relativedelta import relativedelta

import math


class HrAttendanceInhe(models.Model):
    _inherit = "hr.attendance"


    def _get_employee_domain(self):
        employee = self.env['hr.employee'].search(
            [('user_id', '=', self.env.user.id)], limit=1)
        domain = [('id', '=', employee.id)]
        if self.env.user.has_group('hr.group_hr_user'):
            domain = []
        return domain


    name = fields.Char(readonly=True, default="/")
    employee_id = fields.Many2one("hr.employee", string="Warga", domain=_get_employee_domain, default=lambda self: self.env.user.employee_id, required=True)
    working_hours_status = fields.Selection([('not', 'Belum Check Out'), ('kurang', 'Jam Kerja Kurang'), ('aman', 'Jam Kerja Aman')], 
                                            string="Status Jam Kerja", compute='_compute_working_hours_status', 
                                            store=True, default="not")
    min_working_hours = fields.Float(string="Sisa Jam", compute='_get_min_time_work', 
                                     store=True, readonly=True)
    status_potong = fields.Selection([('potong', 'Gaji dipotong'), ('tidak', 'Tidak kena potong')],
                                     compute="_analisi_potong_gaji", store=True)
    kategori_absen = fields.Selection([('absen1', 'Ronda'), ('absen2', 'Kerja Bakti')],
                                     compute="_kategori_absen", store=True)
    checkout_type = fields.Selection([('s', 'System Checkout'), ('m', 'Manual Checkout')], default='m',
                                     string='Checkout Type')
    state = fields.Selection([('to_approve', 'Waiting'), ('approve', 'Approved'), ('refuse', 'Reject')], default='to_approve', readonly=True, tracking=True)
    work_schedule = fields.One2many(related='employee_id.resource_calendar_id.attendance_ids')
    # check_in = fields.Datetime(required=False)


    # def button_to_approve(self):
    #     for abs in self:
    #         zk_finger = abs.env['hr.attendance'].search([('employee_id', '=', abs.id)])
    #         for zk in zk_finger:
    #             # time_finger = zk.check_in.date()
    #             abs.write({'state': 'to_approve'})
    #             return {}
    
    def button_approve(self):
        for rec in self:
            if rec.check_out and rec.check_in:
                app = rec.env['ir.sequence'].next_by_code('sequence.approve.absen')
                if rec.name == "/":
                    rec.name = app

                self.write({'state': 'approve'})
                return {}
    


    def button_refuse(self):
        for rec in self:
            if rec.check_out and rec.check_in:
                rfs =rec.env['ir.sequence'].next_by_code('sequence.refuse.absen')
                if rec.name == "/":
                    rec.name = rfs

                self.write({'state': 'refuse'})
                return {}


    
    @api.depends('check_out', 'check_in')
    def _compute_worked_hours(self):
        d = date.today()
        t_in = time(1, 00)
        t_out = time(10, 00)
        standar_in = datetime.combine(d, t_in)
        standar_out = datetime.combine(d, t_out)
        standar_out = datetime.combine(d, t_out)
        # is_ramadhan = self.env['ir.config_parameter'].sudo().get_param('hr_working_hours.is_ramadhan') Buat Jam Ramadhan
        for attendance in self:
            if attendance.check_out and attendance.check_in:
                if attendance.check_in < standar_in and attendance.check_out < standar_out:
                    # delta = (attendance.check_out - attendance.check_in) - (standar_in - attendance.check_in)
                    # attendance.worked_hours = delta.total_seconds() / 3600.0
                    delta = attendance.check_out - attendance.check_in
                    attendance.worked_hours = delta.total_seconds() / 3600.0
                elif attendance.check_in < standar_in and attendance.check_out > standar_out:
                    delta = attendance.check_out - attendance.check_in
                    attendance.worked_hours = delta.total_seconds() / 3600.0
                elif attendance.check_in >= standar_in:
                    delta = attendance.check_out - attendance.check_in
                    attendance.worked_hours = delta.total_seconds() / 3600.0
                else:
                    attendance.worked_hours = False



    @api.depends('worked_hours')
    def _analisi_potong_gaji(self):
        d = date.today()
        t = time(1, 00)
        standar = datetime.combine(d, t)
        # date_time = now.strftime("%m/%d/%Y, %H:%M:%S")
        # print(f'=================================stan', standar)
        # print(f'=================================chek', self.check_in)
        for pot in self:
            if pot.worked_hours:
                if pot.check_in > standar and pot.min_working_hours > 0:
                    pot.status_potong = 'potong'
                elif pot.check_in < standar and pot.min_working_hours > 0:
                    pot.status_potong = 'potong'
                else:
                    pot.status_potong = 'tidak'

    @api.depends('working_hours_status')
    def _get_min_time_work(self):
        work_time = self.env['ir.config_parameter'].sudo().get_param('hr_working_hours.work_time')
        time = float(work_time)
        for min in self:
            if min.working_hours_status == 'kurang':
                min.min_working_hours = time - min.worked_hours
            else:
                min.min_working_hours = 0



    @api.depends('check_in', 'check_out', 'worked_hours')
    def _compute_working_hours_status(self):
        work_time = self.env['ir.config_parameter'].sudo().get_param('hr_working_hours.work_time')
        time = float(work_time)
        for rec in self:
            if rec.check_out:
                if rec.worked_hours >= time:
                    rec.working_hours_status = 'aman'
                elif rec.worked_hours < time:
                    rec.working_hours_status = 'kurang'
                elif rec.check_out:
                    rec.working_hours_status = 'not'
                else :
                    rec.working_hours_status = 'not'



    @api.depends('check_in', 'check_out')
    def _kategori_absen(self):
        for rec in self.filtered(lambda x: x.check_in and x.check_out):
            day_in = rec.check_in + timedelta(hours=7)
            day_out = rec.check_out + timedelta(hours=7)
            print('day in', day_in)
            print('day out', day_out)
            day_awal = rec.check_in.weekday()
            day_akhir = day_out.weekday()
            print('day_awal', day_awal)
            print('day_akhir', day_akhir)
            work = int(rec.work_schedule.filtered(lambda act: act.dayofweek == str(day_awal) and act.day_period == 'afternoon').hour_from)
            work1 = int(rec.work_schedule.filtered(lambda act: act.dayofweek == str(day_akhir) and act.day_period == 'morning').hour_to)
            hour_morn = time(work)
            print('hour', hour_morn)
            hour_noon = time(work1)
            print('hour_noon', hour_noon)
            standar = datetime.combine(day_in, hour_morn)
            print('standart 1', standar)
            standar1 = datetime.combine(day_out, hour_noon)
            print('standart 2', standar1)

            if day_in and day_out:
                if day_in >= standar and day_out <= standar1:
                    rec.kategori_absen = 'absen1'
                else:
                    rec.kategori_absen = 'absen2'

    


    def check_forget_check_out(self):
        max_hours_work = self.env['ir.config_parameter'].sudo().get_param('hr_working_hours.max_hours_work')
        time = float(max_hours_work)
        # attendance_ids = self.employee_id.resource_calendar_id.attendance_ids
        # attendance_id = attendance_ids.filtered(lambda act: act.dayofweek ==  act.day_period == 'morning')
        # print(f"================================", attendance_id.name)
        for check in self.search([('check_out', '=', False)]):
            leave_time = check.check_in + timedelta(hours=time)
            if check and leave_time < datetime.now():
                vals = {'check_out': leave_time, 'checkout_type': 's'}
                check.write(vals)
            # else:
        return True
    


class DendaAbsensi(models.Model):
    _name = 'denda.absensi'
    _description = 'Denda Ronda'
    _rec_name = 'nama'

    nama = fields.Many2one("hr.employee", string="Nama Warga")
    tanggal_awal = fields.Date(string="Tanggal Awal")
    tanggal_akhir = fields.Date(string="Tanggal Akhir")
    nominal = fields.Float(string="Nominal Denda")
    status = fields.Char(string="Keterangan")


    def check_absen(self):
        warga = self.env['hr.employee'].search([('gender', '=', 'male')])

        start_date = date.today().replace(day=1)
        end_date = start_date+relativedelta(months=+1, day=1, days=-1)

        print('============', start_date)
        print('============', end_date)

        for i in warga:
            status_ronda = self.env['hr.attendance'].search([('employee_id', '=', i.ids), ('state', '=', 'approve'), ('kategori_absen', '=', 'absen1'), 
                                                             ('check_in', '>=', start_date), ('check_out', '<=', end_date)])
            status_kerjabakti = self.env['hr.attendance'].search([('employee_id', '=', i.ids), ('state', '=', 'approve'), ('kategori_absen', '=', 'absen2'),
                                                                  ('check_in', '>=', start_date), ('check_out', '<=', end_date)])

            if not status_kerjabakti and not status_ronda:
                denda = self.env['denda.absensi']
                denda.create({
                    'nama': i.id,
                    'tanggal_awal': start_date,
                    'tanggal_akhir': end_date,
                    'nominal': 40000,
                    'status': 'Tidak Ronda & Tidak Kerja Bakti'
                    })
                
            elif status_kerjabakti and not status_ronda:
                denda = self.env['denda.absensi']
                denda.create({
                    'nama': i.id,
                    'tanggal_awal': start_date,
                    'tanggal_akhir': end_date,
                    'nominal': 25000,
                    'status': 'Tidak Ronda'
                })
            else:   
                if status_ronda and not status_kerjabakti:
                    denda = self.env['denda.absensi']
                    denda.create({
                        'nama': i.id,
                        'tanggal_awal': start_date,
                        'tanggal_akhir': end_date,
                        'nominal': 15000,
                        'status': 'Tidak Kerja Bakti'
                    })
                