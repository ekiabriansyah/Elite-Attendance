from odoo import api,models,fields,_

class WizReportingInventoryBarang(models.TransientModel):
    _name = 'wiz.reporting.inventory.barang'

    barang_ids = fields.Many2many(comodel_name='master.product', string="Nama Barang")
    # tagihan_ids = fields.Many2many(comodel_name='master.tagihan', string="Pembayaran")
    # all_employee = fields.Boolean(string='All Employee',)
    # status_ids = fields.Many2many(comodel_name='alur.kas', string="Status")
    # status = fields.Selection([
    #     ('pengeluaran', 'Pengeluaran'),
    #     ('pemasukan', 'Pemasukan')],
    #     string='Status', required=True)
    

    # @api.onchange('all_employee')
    # def _onchange_all_product(self):
    #     if self.all_employee:
    #         employee_ids = self.env['hr.employee'].search([]).ids
    #         self.employee_ids = [(6,0, employee_ids)]
    #     else:
    #         self.employee_ids = False


    def generate_inv_pdf(self):
        active_ids = self.env.context.get('active_ids', [])
        datas = {
             'ids': active_ids,
             'model': self._name,
             'form': self.read()[0]
        }

        return self.env.ref('hr_cluster.inventory_barang_report_action').report_action([], data=datas)
    

    def generate_inv_excel(self):
        active_ids = self.env.context.get('active_ids', [])
        datas = {
             'ids': active_ids,
             'model': self._name,
             'form': self.read()[0]
        }

        return self.env.ref('hr_cluster.inventory_barang_report_xls_action').report_action([], data=datas)