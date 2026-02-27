from odoo import api, fields, models
from datetime import datetime, timedelta
import numpy as np

 
class AlurKasXlsx(models.AbstractModel):
    _name = 'report.hr_cluster.alurkas_xls_report'
    _inherit = 'report.report_xlsx.abstract'
 
    def generate_xlsx_report(self, workbook, data, obj):
        sheet_all = workbook.add_worksheet('Report Alur Kas')

        header = workbook.add_format({'align': 'center','bold':True, 'bg_color': '#a3ff6b ', 'border': 1})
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
        sheet_all.write(row, col+2, 'Status', header)
        sheet_all.write(row, col+3, 'Nama Product', header)
        sheet_all.write(row, col+4, 'Metode Pembayaran', header)
        sheet_all.write(row, col+5, 'Qty', header)
        sheet_all.write(row, col+6, 'Price', header)
        sheet_all.write(row, col+7, 'Satuan', header)
        sheet_all.write(row, col+8, 'Total', header)


        from_date = data['form']['from_date']
        start_date = datetime.strptime(from_date, '%Y-%m-%d').date()
        to_date = data['form']['to_date']
        end_date = datetime.strptime(to_date, '%Y-%m-%d').date()
        emp = self.env['alur.kas.line'].sudo()
        status = data['form']['status']
        # att = self.env['hr.attendance'].sudo()

        fil_emp = emp.search([
            ('alurkas_id.date', '>=', start_date),
            ('alurkas_id.date', '<=', end_date),
            ('status', '=', status)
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
            sheet_all.write(row, col, rec.alurkas_id.emplo_ids.name, border)
            sheet_all.write(row, col+1, rec.alurkas_id.date, date_style_border)
            sheet_all.write(row, col+2, rec.alurkas_id.status, border)
            sheet_all.write(row, col+3, rec.masterproduct_id.name, border)
            sheet_all.write(row, col+4, rec.metode_pembelian, border)
            sheet_all.write(row, col+5, rec.qty, border)
            sheet_all.write(row, col+6, rec.price, border)
            sheet_all.write(row, col+7, rec.satuan_id, border)
            sheet_all.write(row, col+8, rec.total, border)
