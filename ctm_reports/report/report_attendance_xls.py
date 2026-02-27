from odoo import api, fields, models
from datetime import datetime, timedelta
import numpy as np

 
class ReportAttendanceXlsx(models.AbstractModel):
    _name = 'report.ctm_reports.attendance_employee_report_xls'
    _inherit = 'report.report_xlsx.abstract'
 
    def generate_xlsx_report(self, workbook, data, obj):
        sheet_all = workbook.add_worksheet('Report Attendance')

        header = workbook.add_format({'align': 'center','bold':True, 'bg_color': '#c6ff9f', 'border': 1})
        border = workbook.add_format({'border': 1, 'align': 'center'})
        border_color = workbook.add_format({'border': 1, 'align': 'center', 'bg_color': '#FFC300'})
        date_style_border = workbook.add_format({'border': 1, 'text_wrap': True, 'num_format': 'dd-mm-yyyy'})


        sheet_all.set_column(0, 0, 20)
        sheet_all.set_column(1, 1, 55)
        sheet_all.set_column(8, 8, 20)

        row = 0
        col = 0

        sheet_all.write(row, col, 'Periode Hari', header)

        row = 2
        col = 0

        sheet_all.write(row, col, 'Nama', header)
        sheet_all.write(row, col+1, 'Absen Masuk', header)
        sheet_all.write(row, col+2, 'Absen Keluar', header)
        sheet_all.write(row, col+3, 'Total Jam', header)
        sheet_all.write(row, col+4, 'Kurang Jam', header)
        sheet_all.write(row, col+5, 'Status Absen', header)


        from_date = data['form']['from_date']
        start_date = datetime.strptime(from_date, '%Y-%m-%d').date()
        to_date = data['form']['to_date']
        end_date = datetime.strptime(to_date, '%Y-%m-%d').date()
        employee_ids = data['form']['employee_ids']
        emp = self.env['hr.employee'].sudo()
        att = self.env['hr.attendance'].sudo()

        fil_emp = att.search([
            ('employee_id', '=', employee_ids),
            ('check_in', '>=', start_date),
            ('check_out', '<=', end_date)
        ])

        p = float((end_date).strftime('%d'))
        if p < 31:
            day = np.busday_count( start_date, end_date )
        else:
            tam_days = np.busday_count( start_date, end_date )
            day = tam_days + 1

        row = 0
        col = 0

        sheet_all.write(row, col+1, day, border)

        row = 2
        col = 0

        for rec in fil_emp:
            row += 1
            sheet_all.write(row, col, rec.employee_id.name, border)
            sheet_all.write(row, col+1, rec.check_in, date_style_border)
            sheet_all.write(row, col+2, rec.check_out, date_style_border)
            sheet_all.write(row, col+3, rec.worked_hours, border)
            sheet_all.write(row, col+4, rec.min_working_hours, border)
            sheet_all.write(row, col+5, rec.state, border)
