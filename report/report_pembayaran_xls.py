from odoo import api, fields, models
from datetime import datetime, timedelta
import numpy as np

 
class PembayaranXlsx(models.AbstractModel):
    _name = 'report.hr_cluster.report_tagihan'
    _inherit = 'report.report_xlsx.abstract'
 
    def generate_xlsx_report(self, workbook, data, obj):
        sheet_all = workbook.add_worksheet('Report Pembayaran')

        header = workbook.add_format({'align': 'center','bold':True, 'bg_color': '#7FB3D5', 'border': 1})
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
        sheet_all.write(row, col+1, 'Tanggal', header)
        sheet_all.write(row, col+2, 'Nama Pembayaran', header)
        sheet_all.write(row, col+3, 'Metode Pembayaran', header)
        sheet_all.write(row, col+4, 'Harga', header)
        sheet_all.write(row, col+5, 'Keterangan', header)
        sheet_all.write(row, col+6, 'Total', header)


        from_date = data['form']['from_date']
        start_date = datetime.strptime(from_date, '%Y-%m-%d').date()
        to_date = data['form']['to_date']
        end_date = datetime.strptime(to_date, '%Y-%m-%d').date()
        employee_ids = data['form']['employee_ids']
        emp = self.env['tagihan.bulanan.line'].sudo()
        # att = self.env['hr.attendance'].sudo()

        fil_emp = emp.search([
            ('emplo_ids', 'in', employee_ids),
            ('date', '>=', start_date),
            ('date', '<=', end_date)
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
            sheet_all.write(row, col, rec.emplo_ids.name, border)
            sheet_all.write(row, col+1, rec.date, date_style_border)
            sheet_all.write(row, col+2, rec.tagihan_id.mastertagihan_id.name, border)
            sheet_all.write(row, col+3, rec.metode_pembayaran, border)
            sheet_all.write(row, col+4, rec.price, border)
            sheet_all.write(row, col+5, rec.description, date_style_border)
            sheet_all.write(row, col+6, rec.total, border)
            