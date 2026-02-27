from odoo import api,models,fields,_

class WizReportingSaldoKas(models.TransientModel):
    _name = 'wiz.reporting.saldo.kas'

    from_date = fields.Date("From Date")
    to_date = fields.Date("To Date")
    # status_ids = fields.Many2many(comodel_name='alur.kas', string="Status")
    # status = fields.Selection([
    #     ('pengeluaran', 'Pengeluaran'),
    #     ('pemasukan', 'Pemasukan')],
    #     string='Status', required=True)
    

    def generate_pdf(self):
        active_ids = self.env.context.get('active_ids', [])
        datas = {
             'ids': active_ids,
             'model': self._name,
             'form': self.read()[0]
        }

        return self.env.ref('hr_cluster.saldo_kas_report_action').report_action([], data=datas)


    def generate_excel(self):
        active_ids = self.env.context.get('active_ids', [])
        datas = {
             'ids': active_ids,
             'model': self._name,
             'form': self.read()[0]
        }

        return self.env.ref('hr_cluster.saldo_kas_report_xls').report_action([], data=datas)
  