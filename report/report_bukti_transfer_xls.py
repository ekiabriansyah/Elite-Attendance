from odoo import api, fields, models
from datetime import datetime, timedelta
import numpy as np

 
class BuktiTransferXlsx(models.AbstractModel):
    _name = 'report.hr_cluster.bukti_transfer_report_xls'
    _inherit = 'report.report_xlsx.abstract'
 
    def generate_xlsx_report(self, workbook, data, obj):
        sheet_all = workbook.add_worksheet('Report Bukti Transfer')

        header = workbook.add_format({'align': 'center','bold':True, 'bg_color': '#c29fff', 'border': 1})
        border = workbook.add_format({'border': 1, 'align': 'center'})
        border_color = workbook.add_format({'border': 1, 'align': 'center', 'bg_color': '#c29fff'})
        date_style_border = workbook.add_format({'border': 1, 'text_wrap': True, 'num_format': 'dd-mm-yyyy'})


        sheet_all.set_column(0, 0, 20)
        sheet_all.set_column(1, 1, 55)
        sheet_all.set_column(8, 8, 20)

        row = 0
        col = 0

        sheet_all.write(row, col, 'Kode', header)
        sheet_all.write(row, col+1, 'Nama', header)
        sheet_all.write(row, col+2, 'Pembayaran', header)
        sheet_all.write(row, col+3, 'Metode Transfer', header)
        sheet_all.write(row, col+4, 'Pemilik Rekening', header)
        sheet_all.write(row, col+5, 'Keterangan', header)


        employee_ids = data['form']['employee_ids']
        tagihan_ids = data['form']['tagihan_ids']
        emp = self.env['bukti.transfer'].sudo()
        # att = self.env['hr.attendance'].sudo()

        fil_emp = emp.search([
            ('emplo_ids', 'in', employee_ids),
            ('tagihan_ids', 'in', tagihan_ids),
        ])

        row = 0
        col = 0

        for rec in fil_emp:
            row += 1
            sheet_all.write(row, col, rec.ref, border)
            sheet_all.write(row, col+1, rec.emplo_ids.name, border)
            sheet_all.write(row, col+2, rec.tagihan_ids.name, border)
            sheet_all.write(row, col+3, rec.metode_transfer, border)
            sheet_all.write(row, col+4, rec.pemilik_rekening.name, border)
            sheet_all.write(row, col+5, rec.tujuan, border)
