from odoo import api,models,fields,_

class WizReportingAlurKas(models.TransientModel):
    _name = 'wiz.reporting.alur.kas'

    from_date = fields.Date("From Date")
    to_date = fields.Date("To Date")
    # status_ids = fields.Many2many(comodel_name='alur.kas', string="Status")
    status = fields.Selection([
        ('pengeluaran', 'Pengeluaran'),
        ('pemasukan', 'Pemasukan')],
        string='Status', required=True)
    

    def generate_pdf(self):
        active_ids = self.env.context.get('active_ids', [])
        datas = {
             'ids': active_ids,
             'model': self._name,
             'form': self.read()[0]
        }

        return self.env.ref('hr_cluster.pengeluaran_employee_report_action').report_action([], data=datas)
    

    def generate_excel(self):
        active_ids = self.env.context.get('active_ids', [])
        datas = {
             'ids': active_ids,
             'model': self._name,
             'form': self.read()[0]
        }

        return self.env.ref('hr_cluster.alurkas_report_xls_action').report_action([], data=datas)

  