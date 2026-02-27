from odoo import api, fields, models
from datetime import datetime, timedelta
import numpy as np

 
class BuktiTransferXlsx(models.AbstractModel):
    _name = 'report.hr_cluster.inventory_barang_report_xls'
    _inherit = 'report.report_xlsx.abstract'
 
    def generate_xlsx_report(self, workbook, data, obj):
        sheet_all = workbook.add_worksheet('Report Inventory Barang')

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
        sheet_all.write(row, col+1, 'Nama Barang', header)
        sheet_all.write(row, col+2, 'Periode Tanggal', header)
        sheet_all.write(row, col+3, 'Quantity', header)
        sheet_all.write(row, col+4, 'Variance', header)
        sheet_all.write(row, col+5, 'Satuan', header)
        sheet_all.write(row, col+6, 'Keterangan', header)


        barang_ids = data['form']['barang_ids']
        emp = self.env['inventory.barang'].sudo()
        # att = self.env['hr.attendance'].sudo()

        fil_emp = emp.search([
            ('masterproduct_id', '=', barang_ids),
        ])

        row = 0
        col = 0

        for rec in fil_emp:
            row += 1
            sheet_all.write(row, col, rec.ref, border)
            sheet_all.write(row, col+1, rec.masterproduct_id.name, border)
            sheet_all.write(row, col+2, rec.date, border)
            sheet_all.write(row, col+3, rec.inventory_line.qty_variance, border)
            sheet_all.write(row, col+4, rec.inventory_line.variance.variance, border)
            sheet_all.write(row, col+5, rec.satuan, border)
            sheet_all.write(row, col+6, rec.remaks, border)
