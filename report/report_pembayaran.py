
from re import A
from odoo import _, api, fields, models
from odoo.exceptions import UserError
from datetime import datetime, timedelta
from odoo.exceptions import UserError
import numpy as np

class ReportStockCardPembayaran(models.AbstractModel):
    _name = 'report.hr_cluster.pembayaran_employee_report'

    @api.model
    def _get_report_values(self, docids, data=None):
        condition_location = []
        from_date = data['form']['from_date']
        start_date = datetime.strptime(from_date, '%Y-%m-%d').date()
        to_date = data['form']['to_date']
        end_date = datetime.strptime(to_date, '%Y-%m-%d').date()
        employee_ids = data['form']['employee_ids']
        emp = self.env['tagihan.bulanan.line'].sudo()
        # att = self.env['hr.attendance'].sudo()

        fil_emp = emp.search([
            ('emplo_ids', '=', employee_ids),
            ('date', '>=', start_date),
            ('date', '<=', end_date)
        ])

        p = float((end_date).strftime('%d'))
        if p < 31:
            day = np.busday_count( start_date, end_date )
        else:
            tam_days = np.busday_count( start_date, end_date )
            day = tam_days + 1

        return{
            'start_date' : start_date,
            'end_date': end_date,
            'work' : day,
            'employee': fil_emp,
        }
    


class ReportAlurKas(models.AbstractModel):
    _name = 'report.hr_cluster.alurkas_report'

    @api.model
    def _get_report_values(self, docids, data=None):
        condition_location = []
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
        print('============', p)
        if p < 31:
            day = np.busday_count( start_date, end_date )
        else:
            tam_days = np.busday_count( start_date, end_date )
            day = tam_days + 1

        return{
            'start_date' : start_date,
            'end_date': end_date,
            'work' : day,
            'employee': fil_emp,
        }



class ReportStockCardSaldoKas(models.AbstractModel):
    _name = 'report.hr_cluster.saldo_kas_report'

    @api.model
    def _get_report_values(self, docids, data=None):
        condition_location = []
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

        return{
            'start_date' : start_date,
            'end_date': end_date,
            'work' : day,
            'employee': fil_emp,
        }
    


class ReportStockCardBuktiTransfer(models.AbstractModel):
    _name = 'report.hr_cluster.bukti_transfer_report'

    @api.model
    def _get_report_values(self, docids, data=None):
        condition_location = []
        # from_date = data['form']['from_date']
        # start_date = datetime.strptime(from_date, '%Y-%m-%d').date()
        # to_date = data['form']['to_date']
        # end_date = datetime.strptime(to_date, '%Y-%m-%d').date()
        employee_ids = data['form']['employee_ids']
        tagihan_ids = data['form']['tagihan_ids']
        emp = self.env['bukti.transfer'].sudo()
        # att = self.env['hr.attendance'].sudo()

        fil_emp = emp.search([
            ('emplo_ids', '=', employee_ids),
            ('tagihan_ids', '=', tagihan_ids),
        ])

        # p = float((end_date).strftime('%d'))
        # if p < 31:
        #     day = np.busday_count( start_date, end_date )
        # else:
        #     tam_days = np.busday_count( start_date, end_date )
        #     day = tam_days + 1

        return{
            'employee': fil_emp,
        }




class ReportInventoryBarang(models.AbstractModel):
    _name = 'report.hr_cluster.inventory_barang_report'

    @api.model
    def _get_report_values(self, docids, data=None):
        condition_location = []
        # from_date = data['form']['from_date']
        # start_date = datetime.strptime(from_date, '%Y-%m-%d').date()
        # to_date = data['form']['to_date']
        # end_date = datetime.strptime(to_date, '%Y-%m-%d').date()
        barang_ids = data['form']['barang_ids']
        emp = self.env['inventory.barang'].sudo()
        # att = self.env['hr.attendance'].sudo()

        fil_emp = emp.search([
            ('masterproduct_id', '=', barang_ids),
        ])

        # p = float((end_date).strftime('%d'))
        # if p < 31:
        #     day = np.busday_count( start_date, end_date )
        # else:
        #     tam_days = np.busday_count( start_date, end_date )
        #     day = tam_days + 1

        return{
            'employee': fil_emp,
        }


# class ReportStockCardPemasukan(models.AbstractModel):
#     _name = 'report.hr_cluster.pemasukan_employee_report'

#     @api.model
#     def _get_report_values(self, docids, data=None):
#         condition_location = []
#         from_date = data['form']['from_date']
#         start_date = datetime.strptime(from_date, '%Y-%m-%d').date()
#         to_date = data['form']['to_date']
#         end_date = datetime.strptime(to_date, '%Y-%m-%d').date()
#         emp = self.env['alur.kas'].sudo()
#         status_ids = data['form']['status_ids']
#         # att = self.env['hr.attendance'].sudo()

#         fil_emp = emp.search([
#             ('date', '>=', start_date),
#             ('date', '<=', end_date),
#             ('ref', '=', status_ids)
#         ])

#         p = float((end_date).strftime('%d'))
#         if p < 31:
#             day = np.busday_count( start_date, end_date )
#         else:
#             tam_days = np.busday_count( start_date, end_date )
#             day = tam_days + 1

#         return{
#             'start_date' : start_date,
#             'end_date': end_date,
#             'work' : day,
#             'employee': fil_emp,
#         }