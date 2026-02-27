from odoo import api, fields, models
from datetime import datetime, timedelta
import numpy as np

 
class SaldoKasXlsx(models.AbstractModel):
    _name = 'report.hr_cluster.saldo_kas_report_xls'
    _inherit = 'report.report_xlsx.abstract'
 
    def generate_xlsx_report(self, workbook, data, obj):
        sheet_all = workbook.add_worksheet('Report Saldo Kas')

        header = workbook.add_format({'align': 'center','bold':True, 'bg_color': '#ffe96b', 'border': 1})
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

        sheet_all.write(row, col, 'Ref', header)
        sheet_all.write(row, col+1, 'Status', header)
        sheet_all.write(row, col+2, 'Nama', header)
        sheet_all.write(row, col+3, 'Tanggal', header)
        sheet_all.write(row, col+4, 'Debit', header)
        sheet_all.write(row, col+5, 'Credit', header)
        sheet_all.write(row, col+6, 'Balance', header)


        from_date = data['form']['from_date']
        start_date = datetime.strptime(from_date, '%Y-%m-%d').date()
        to_date = data['form']['to_date']
        end_date = datetime.strptime(to_date, '%Y-%m-%d').date()
        emp = self.env['saldo.kas.line'].sudo()
        # att = self.env['hr.attendance'].sudo()

        fil_emp = emp.search([
            ('date', '>=', start_date),
            ('date', '<=', end_date),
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
            sheet_all.write(row, col, rec.ref, border)
            sheet_all.write(row, col+1, rec.status, border)
            sheet_all.write(row, col+2, rec.employee.name, border)
            sheet_all.write(row, col+3, rec.date, date_style_border)
            sheet_all.write(row, col+4, rec.debit, border)
            sheet_all.write(row, col+5, rec.credit, border)
            sheet_all.write(row, col+6, rec.balance, border)

