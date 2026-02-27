from random import randint
from odoo import api, fields, models
from datetime import timedelta, datetime, date
from odoo.exceptions import UserError, ValidationError

try:
  import qrcode
except ImportError:
  qrcode = None
try:
  import base64
except ImportError:
  base64 = None
from io import BytesIO



class TagihanBulanan(models.Model):
    _name = 'tagihan.bulanan'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Tagihan Bulanan'
    _rec_name = 'mastertagihan_id'

    # def get_default_color(self):
    #     return randint(1, 11)

    ref = fields.Char(string='Referensi', readonly=True, default='/')
    mastertagihan_id = fields.Many2one('master.tagihan', string='Pembayaran', tracking=True , required=True)
    tagihan_line = fields.One2many('tagihan.bulanan.line', 'tagihan_id', string='Pembayaran List', tracking=True)
    price = fields.Float(string='Harga', related='mastertagihan_id.price', store=True)
    date = fields.Date(string="Periode Tanggal", tracking=True, required=True)
    total_amounts = fields.Float(string="Total Pembayaran", store=True, compute='_compute_amounts', tracking=True)
    
    
    @api.depends('tagihan_line.price')
    def _compute_amounts(self):
        for order in self:
            order_lines = order.tagihan_line.filtered(lambda x: x.emplo_ids)

            order.total_amounts = sum(order_lines.mapped('price'))


    # _sql_constraints = [
    #     ('nama_kursus_unik', 'UNIQUE(name)', 'Judul kursus harus unik'),
    #     ('nama_keterangan_cek', 'CHECK(name != description)', 'Judul kursus dan keterangan tidak boleh sama ')
    # ]

    @api.model
    def create(self, vals):
        vals['ref'] = self.env['ir.sequence'].next_by_code('tagihan.bulanan')
        return super(TagihanBulanan, self).create(vals)


    # def copy(self, default=None):
    #     default = dict(default or {})
    #     default.update(name=("%s (copy)") % (self.name or ''))
    #     return super(TagihanBulanan, self).copy(default)
    


class TagihanBulananLine(models.Model):
    _name = 'tagihan.bulanan.line'
    _description = 'Tagihan Bulanan Line'
    _rec_name = 'tagihan_id' 

    # def get_default_color(self):
    #     return randint(1, 11)

    emplo_ids = fields.Many2one('hr.employee', string='Nama')
    date = fields.Date(string="Tanggal Pembayaran", tracking=True, required=True)
    description = fields.Text(string='Keterangan', tracking=True, required=False)
    tagihan_id = fields.Many2one('tagihan.bulanan', string="Pembayaran", tracking=True)
    total = fields.Float(string='Total Harga', tracking=True)
    price = fields.Float(string='Nominal', related='tagihan_id.mastertagihan_id.price', store=True)
    tagihan_status = fields.Selection([('lunas', 'Lunas')], string="Status Pembayaran", default='lunas')
    metode_pembayaran = fields.Selection([
        ('cash', 'Cash'),
        ('transfer', 'Transfer Bank'),
        ('shopeepay', 'Shoppe Pay'),
        ('gopay', 'Gopay'),
        ('ovo', 'Ovo'),
        ('dana', 'Dana')],
        string='Metode Pembayaran', required=True)
    
    # _sql_constraints = [
    #     ('nama_kursus_unik', 'UNIQUE(name)', 'Judul kursus harus unik'),
    #     ('nama_keterangan_cek', 'CHECK(name != description)', 'Judul kursus dan keterangan tidak boleh sama ')
    # ]

    # @api.model
    # def create(self, vals):
    #     vals['ref'] = self.env['ir.sequence'].next_by_code('training.course')
    #     return super(TrainingCourse, self).create(vals)

    # def copy(self, default=None):
    #     default = dict(default or {})
    #     default.update(name=("%s (copy)") % (self.name or ''))
    #     return super(TrainingCourse, self).copy(default)
    
    


class MasterTagihan(models.Model):
    _name = 'master.tagihan'
    _description = 'Master Pembayaran'

    name = fields.Char(string='Nama Pembayaran', required=True)
    price = fields.Float(string='Nominal Pembayaran', required=True)
    status = fields.Selection([
        ('half', 'Half'),
        ('all', 'All')],
        string='Status', required=True)
    


class InheritHrEmployee(models.Model):
    _inherit = 'hr.employee'

    pembayaran = fields.Many2many('master.tagihan', string='Pembayaran')



class AlurKas(models.Model):
    _name = 'alur.kas'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Alur Kas'
    _rec_name = 'ref'

    # def get_default_color(self):
    #     return randint(1, 11)

    def _get_employee_domain(self):
        employee = self.env['hr.employee'].search(
            [('user_id', '=', self.env.user.id)], limit=1)
        domain = [('id', '=', employee.id)]
        if self.env.user.has_group('hr.group_hr_user'):
            domain = []
        return domain

    emplo_ids = fields.Many2one('hr.employee', domain=_get_employee_domain, default=lambda self: self.env.user.employee_id, string='Nama', required=True)
    ref = fields.Char(string='Referensi', readonly=True, default='/')
    alurkas_line = fields.One2many('alur.kas.line', 'alurkas_id', string='Pengeluaran List', tracking=True)
    date = fields.Date(string="Periode Tanggal", tracking=True, required=True)
    state = fields.Selection([('draft', 'Draft'), ('to_approve', 'Waiting'), ('approve', 'Approved'), ('refuse', 'Reject')], string='Status Order', default='draft', tracking=True)
    status = fields.Selection([
        ('pengeluaran', 'Pengeluaran'),
        ('pemasukan', 'Pemasukan')],
        string='Status', required=True, readonly=True)
    total_amounts = fields.Float(string="Total Pembayaran", store=True, compute='_compute_amounts', tracking=True)
    total_qty = fields.Float(string='Total Qty', compute='_compute_total_qty', tracking=True, store=True)

    def button_to_approve(self):
        for abs in self:
            zk_finger = abs.env['alur.kas'].search([('emplo_ids', '=', abs.emplo_ids.id)])
            for zk in zk_finger:
                abs.write({'state': 'to_approve'})
                return {}
            
    def button_approve(self):
        for rec in self:
            qtyall = 0
            if rec.status == 'pengeluaran':
                app = rec.env['ir.sequence'].next_by_code('sequence.approve.out')
                if rec.ref == "/":
                    rec.ref = app

                    saldokasline = rec.env['saldo.kas.line']
                    saldokasline.create({
                        'employee': rec.emplo_ids.id,
                        'status': rec.status,
                        'ref': rec.ref,
                        'date': rec.date,
                        'total_amounts': rec.total_amounts,
                    })


                    for pro in self.alurkas_line:
                        prod = rec.env['master.product'].search([('id', '=', pro.masterproduct_id.id)])
                        qtyall = prod.qty_product + pro.qty
                        prod.write({
                            'qty_product' : qtyall
                        })

                
                self.write({'state': 'approve'})
                return {}
            else:
                app = rec.env['ir.sequence'].next_by_code('sequence.approve.in')
                if rec.ref == "/":
                    rec.ref = app

                    saldokasline = rec.env['saldo.kas.line']
                    saldokasline.create({
                        'employee': rec.emplo_ids.id,
                        'status': rec.status,
                        'ref': rec.ref,
                        'date': rec.date,
                        'total_amounts': rec.total_amounts,
                    })

                self.write({'state': 'approve'})
                return {}
    

    def button_refuse(self):
        for rec in self:
            if rec.status == 'pengeluaran':
                rfs =rec.env['ir.sequence'].next_by_code('sequence.refuse.out')
                if rec.ref == "/":
                    rec.ref = rfs
                self.write({'state': 'refuse'})
                return {}
            else:
                rfs =rec.env['ir.sequence'].next_by_code('sequence.refuse.in')
                if rec.ref == "/":
                    rec.ref = rfs
                self.write({'state': 'refuse'})
                return {}
            

    @api.depends('alurkas_line.total')
    def _compute_amounts(self):
        for order in self:
            order_lines = order.alurkas_line.filtered(lambda x: x.masterproduct_id)

            order.total_amounts = sum(order_lines.mapped('total'))



    @api.depends('alurkas_line.qty')
    def _compute_total_qty(self):
        for tot in self:
            order_lines = tot.alurkas_line.filtered(lambda x: x.masterproduct_id)
            tot.total_qty = sum(order_lines.mapped('qty'))
 

    # method untuk membuat referensi otomatis ketika klik button save atau send
    # @api.model
    # def create(self, vals):
    #     vals['ref'] = self.env['ir.sequence'].next_by_code('pembelian')
    #     return super(Pembelian, self).create(vals)

    # def copy(self, default=None):
    #     default = dict(default or {})
    #     default.update(name=("%s (copy)") % (self.name or ''))
    #     return super(TagihanBulanan, self).copy(default)
    


class AlurKasLine(models.Model):
    _name = 'alur.kas.line'
    _description = 'Alur Kas Line'
    _rec_name = 'alurkas_id' 

    # def get_default_color(self):
    #     return randint(1, 11)

    masterproduct_id = fields.Many2one('master.product', string='Products', tracking=True , required=True)
    description = fields.Text(string='Keterangan', tracking=True, required=False)
    alurkas_id = fields.Many2one('alur.kas', string="Referensi", tracking=True)
    total = fields.Float(string='Total Harga', compute='_compute_total_harga', tracking=True, store=True)
    qty = fields.Float(string='Quantity', tracking=True, required=True, default=1)
    # variance = fields.Char(string='Variance', related='masterproduct_id.variance_ids.variance', store=True, readonly=False)
    price = fields.Float(string='Harga', related='masterproduct_id.price', store=True, readonly=False)
    satuan_id = fields.Char(string='Satuan', related='masterproduct_id.satuan_ids.satuan', store=True)
    status = fields.Selection(string='Status', related='alurkas_id.status', store=True, readonly=True)
    metode_pembelian = fields.Selection([
        ('cash', 'Cash'),
        ('transfer', 'Transfer Bank'),
        ('shopeepay', 'Shoppe Pay'),
        ('gopay', 'Gopay'),
        ('ovo', 'Ovo'),
        ('dana', 'Dana')],
        string='Metode Pembelian', required=True)
    qr_code = fields.Binary("QR Code", compute='generate_qr_code')



    @api.depends('qty')
    def generate_qr_code(self):
        for rec in self:
            if qrcode and base64:
                qr = qrcode.QRCode(
                    version=1,
                    error_correction=qrcode.constants.ERROR_CORRECT_L,
                    box_size=3,
                    border=4,
                )
                qr.add_data("qty : ")
                qr.add_data(rec.qty)
                qr.add_data(", total : ")
                qr.add_data(rec.total)
                qr.add_data(", metode_pembelian : ")
                qr.add_data(rec.metode_pembelian)
                qr.make(fit=True)
                img = qr.make_image()
                temp = BytesIO()
                img.save(temp, format="PNG")
                qr_image = base64.b64encode(temp.getvalue())
                rec.update({'qr_code': qr_image})
    


    @api.depends('qty')
    def _compute_total_harga(self):
        for tot in self:
            tot.total = tot.qty * tot.price

    


class MasterProducts(models.Model):
    _name = 'master.product'
    _description = 'Master Products'
    _rec_name = 'name'


    name = fields.Char(string='Nama Product', required=True)
    status = fields.Selection([
        ('pengeluaran', 'Pengeluaran'),
        ('pemasukan', 'Pemasukan')],
        string='Status', required=True)
    price = fields.Float(string='Harga', required=True)
    variance_ids = fields.Many2many('master.variance', string='Variance')
    satuan_ids = fields.Many2many('master.satuan', string='Satuan')
    type_product = fields.Selection([
        ('tidakhabispakai', 'Tidak Habis Pakai'),
        ('habispakai', 'Habis Pakai')],
        string='Type Product', required=True)
    qty_product = fields.Float(String='Qty Product', readonly=True)
    


class MasterVariance(models.Model):
    _name = 'master.variance'
    _description = 'Master Variance'
    _rec_name = 'variance'

    variance = fields.Char(string='Nama Variance', required=True)



class MasterSatuan(models.Model):
    _name = 'master.satuan'
    _description = 'Master Satuan'
    _rec_name = 'satuan'

    satuan = fields.Char(string='Nama Satuan', required=True)



class InventoryBarang(models.Model):
    _name = 'inventory.barang'
    _description = 'Inventory Barang'
    _rec_name = 'ref'

    ref = fields.Char(string='Referensi', readonly=True, default='/')
    bundle_line = fields.One2many('inventory.bundle', 'bundle_id', string='Bundle List', tracking=True)
    inventory_line = fields.One2many('inventory.barang.line', 'inventory_id', string='Inventory List', tracking=True)
    masterproduct_id = fields.Many2one('master.product', string='Nama Barang', tracking=True, required=True)
    alurkasline_id = fields.Many2one('alur.kas.line', string='Alur Kas Line')
    date = fields.Date(string="Periode Tanggal", tracking=True, required=False)
    qty_bundle = fields.Float(string='Qty Bundle', tracking=True, required=True, default=1)
    remaks = fields.Text(string='Keterangan', tracking=True, required=False)
    satuan = fields.Char(string='Satuan', related='masterproduct_id.satuan_ids.satuan', store=True, readonly=True)
    state = fields.Selection([('draft', 'Draft'), ('to_approve', 'Waiting'), ('approve', 'Approved'), ('refuse', 'Reject')], string='Status Inventory', default='draft', tracking=True)



    def button_to_approve(self):
        for abs in self:
            abs.write({'state': 'to_approve'})
            return {}
            

    def button_approve(self):
        for rec in self:
            qtyall = 0

            app = rec.env['ir.sequence'].next_by_code('inventory.barang')
            if rec.ref == "/":
                rec.ref = app

                for pro in self.masterproduct_id:
                    prod = rec.env['master.product'].search([('id', '=', pro.id)])
                    qtyall = prod.qty_product
                    for i in self.inventory_line:
                        qtyall -= i.qty_variance
                    prod.write({
                        'qty_product' : qtyall
                    })

                for inv in self.inventory_line.filtered(lambda x: x.qty_variance > 0):
                    bundle = rec.env['inventory.bundle'].search([('id', '=', inv.bundle_id.id)])
                    bundle.create({
                        'masterproduct_id' : rec.masterproduct_id.id,
                        'variance' : inv.variance.id,
                        'qty_variance' : inv.qty_variance,
                        'balance' : inv.balance,
                    })

            self.write({'state': 'approve'})
            return {}
        

    def button_refuse(self):
        for rec in self:
            rfs =rec.env['ir.sequence'].next_by_code('sequence.refuse.out')
            if rec.ref == "/":
                rec.ref = rfs
            self.write({'state': 'refuse'})
            return {}
            
            

    @api.onchange('masterproduct_id')
    def onchangeVariant(self):
        product = self.masterproduct_id
        for rec in product:
            self.write({'inventory_line':  [(0, 0, {'variance': line.id}) for line in rec.variance_ids]})
        # self.write({'inventory_line':  [(6, 0, product.variance_ids.ids)]})

    
    @api.onchange('qty_bundle')
    def onchangeQtyBundle(self):
        inventory = sum(self.inventory_line.mapped('qty_variance'))
        hasil = 0
        for rec in self.inventory_line:
            hasil = int(rec.qty_variance / self.qty_bundle)
            # hasil_mod = rec.qty_variance % self.qty_bundle
            self.write({ 'inventory_line':[(1, rec.id, {
                    'hasil_bundle': hasil
                })]
            })



class InventoryBarangLine(models.Model):
    _name = 'inventory.barang.line'
    _description = 'Inventory Barang Line'
    _rec_name = 'inventory_id'


    bundle_id = fields.Many2one('inventory.bundle', string="Inventory Barcode")
    inventory_id = fields.Many2one('inventory.barang', string="Inventory Barang")
    masterproduct_id = fields.Many2one(related='inventory_id.masterproduct_id', string="Master Variance", tracking=True)
    qty_id = fields.Many2one('alur.kas.line', required=False)
    qty_variance = fields.Float(string='Qty Variance', tracking=True, required=True, default=1)
    hasil_bundle = fields.Float(string='Qty Bundle')
    balance = fields.Float(string='Balance', tracking=True, required=False, readonly=True)
    variance = fields.Many2one('master.variance', tracking=True)
    total = fields.Float(string='Total Qty', tracking=True, readonly=True)
    qty_master_product = fields.Float(string='Qty', related='masterproduct_id.qty_product', store=True, readonly=True)
    balance = fields.Float(string='Balance')


    @api.onchange('qty_variance')
    def onchangeBalance(self):
        hasil = 0
        for rec in self:
            hasil = int(rec.qty_master_product - self.qty_variance)
            rec.balance = hasil
            



class InventoryBundle(models.Model):
    _name = 'inventory.bundle'
    _description = 'Inventory Bundle'
    _rec_name = 'bundle_id'

    bundle_id = fields.Many2one('inventory.barang', string="Inventory Barang")
    masterproduct_id = fields.Many2one('master.product', string="Master Variance", tracking=True)
    qty_variance = fields.Float(string='Quantity', tracking=True, default=1)
    hasil_bundle = fields.Float(string='Qty Bundle')
    balance = fields.Float(string='Balance', tracking=True, readonly=True)
    variance = fields.Many2one('master.variance')
    total = fields.Float(string='Total Qty', tracking=True, readonly=True)



class SaldoKas(models.Model):
    _name = 'saldo.kas'
    _description = 'Saldo Kas'
    _rec_name = 'mata_uang'

    saldo = fields.Float(string='Nominal Saldo', tracking=True, required=True)
    date = fields.Date(string="Periode Tanggal", tracking=True, required=True)
    mata_uang = fields.Selection([
        ('usd', 'USD'),
        ('hkd', 'HKD'),
        ('idr', 'IDR'),
        ('euro', 'EURO')],
        string='Mata Uang')
    saldokasline_id = fields.One2many('saldo.kas.line', 'saldokas_id', string='Saldo Kas List', tracking=True)



class SaldoKasLine(models.Model):
    _name = 'saldo.kas.line'
    _description = 'Saldo Kas Line'
    _rec_name = 'ref'

    saldokas_id = fields.Many2one('saldo.kas', string="Saldo Kas", tracking=True)
    ref = fields.Char(string='Referensi', readonly=True, default='/')
    employee = fields.Many2one('hr.employee', string='Nama', required=True)
    date = fields.Date(string="Periode Tanggal", tracking=True, required=True)
    masterproduct = fields.Many2one('master.product', string='Products', tracking=True , required=False)
    keterangan = fields.Text(string='Keterangan', tracking=True, required=False)
    alurkas_line = fields.One2many('alur.kas.line', 'alurkas_id', string='Pengeluaran List', tracking=True)
    total = fields.Float(string='Total Harga', compute='_compute_total_harga', tracking=True, store=True)
    quantity = fields.Float(string='Quantity', tracking=True, required=False, default=1)
    price = fields.Float(string='Harga', related='masterproduct.price', store=True, readonly=False, required=False)
    product = fields.Char(string='Product', related='masterproduct.name', store=True, readonly=False, required=False)
    status = fields.Selection([
        ('pengeluaran', 'Pengeluaran'),
        ('pemasukan', 'Pemasukan')],
        string='Status', required=True, readonly=True)
    debit = fields.Float(string='Debit', tracking=True, required=False, default=0)
    credit = fields.Float(string='Credit', tracking=True, required=False, default=0)
    balance = fields.Float(string='Balance', compute='_compute_balance', tracking=True, required=False, default=0)
    total_amounts = fields.Float(string="Total Pembayaran", store=True, compute='_compute_total_harga', tracking=True)


    @api.depends('quantity')
    def _compute_total_harga(self):
        for tot in self:
            tot.total = tot.quantity * tot.price
        if tot.status == 'pemasukan':
                tot.debit = tot.total_amounts
        else:
            tot.credit = tot.total_amounts



    @api.depends('debit', 'credit')
    def _compute_balance(self):
        for tot in self:
            tot.balance = tot.debit - tot.credit



class MasterTransfer(models.Model):
    _name = 'master.transfer'
    _description = 'Master Transfer'
    _rec_name = 'name'


    bank = fields.Char(string='Nama Bank')
    name = fields.Char(string='Atas Nama')
    nomer_rekening = fields.Char(string='Nomer Rekening')
    kode_barcode = fields.Binary(string='Kode Barcode')



class BuktiTransfer(models.Model):
    _name = 'bukti.transfer'
    _description = 'Bukti Transfer'
    _rec_name = 'emplo_ids'


    ref = fields.Char(string='Kode Transaksi', readonly=True, default='/')
    emplo_ids = fields.Many2one('hr.employee', string='Nama', required=True)
    tagihan_ids = fields.Many2one('master.tagihan', string='Nama Tagihan', required=True)
    tujuan = fields.Char(string='Keterangan')
    metode_transfer = fields.Selection([
        ('cash', 'Cash'),
        ('transfer', 'Transfer Bank'),
        ('shopeepay', 'Shoppe Pay'),
        ('gopay', 'Gopay'),
        ('ovo', 'Ovo'),
        ('dana', 'Dana')],
        string='Metode Transfer', required=True)
    pemilik_rekening = fields.Many2one('master.transfer', string='Pemilik Rekening', tracking=True, required=True)
    upload_file = fields.Binary(string='Upload Bukti Transfer', required=True)


    @api.model
    def create(self, vals):
        vals['ref'] = self.env['ir.sequence'].next_by_code('bukti.transfer')
        return super(BuktiTransfer, self).create(vals)




class InheritHrEmployee(models.Model):
    _inherit = 'hr.employee'

    pembelian = fields.Many2many('master.pembelian', string='Pembelian')



















class TrainingCourse(models.Model):
    _name = 'training.course'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Training Kursus'

    def get_default_color(self):
        return randint(1, 11)

    ref = fields.Char(string='Referensi', readonly=True, default='/')
    name = fields.Char(string='Judul', required=True, tracking=True)
    description = fields.Text(string='Keterangan', tracking=True)
    user_id = fields.Many2one('res.users', string="Penanggung Jawab", tracking=True)
    session_line = fields.One2many('training.session', 'course_id', string='Sesi', tracking=True)
    product_ids = fields.Many2many('product.product', 'course_product_rel', 'course_id', 'product_id', 'Cendera Mata', tracking=True)
    level = fields.Selection([('basic', 'Dasar'), ('advanced', 'Lanjutan')], string='Tingkatan', default='basic')
    color = fields.Integer('Warna', default=get_default_color)
    email = fields.Char(string="Email", related='user_id.login')

    _sql_constraints = [
        ('nama_kursus_unik', 'UNIQUE(name)', 'Judul kursus harus unik'),
        ('nama_keterangan_cek', 'CHECK(name != description)', 'Judul kursus dan keterangan tidak boleh sama ')
    ]

    @api.model
    def create(self, vals):
        vals['ref'] = self.env['ir.sequence'].next_by_code('training.course')
        return super(TrainingCourse, self).create(vals)

    def copy(self, default=None):
        default = dict(default or {})
        default.update(name=("%s (copy)") % (self.name or ''))
        return super(TrainingCourse, self).copy(default)



class TrainingSession(models.Model):
    _name = 'training.session'
    _description = 'Training Sesi'

    def default_partner_id(self):
        instruktur = self.env['res.partner'].search(['|', ('instructor', '=', True), ('category_id.name', 'ilike', 'Pengajar')], limit=1)
        return instruktur

    @api.depends('seats', 'attendee_ids')
    def compute_taken_seats(self):
        for sesi in self:
            sesi.taken_seats = 0
            if sesi.seats and sesi.attendee_ids:
                sesi.taken_seats = 100 * len(sesi.attendee_ids) / sesi.seats

    @api.depends('start_date', 'duration')
    def get_end_date(self):
        for sesi in self:
            if not sesi.start_date:
                sesi.end_date = sesi.start_date
                continue

            start = fields.Date.from_string(sesi.start_date)
            sesi.end_date = start + timedelta(days=sesi.duration)

    def set_end_date(self):
        for sesi in self:
            if not (sesi.start_date and sesi.end_date):
                continue

            start_date = fields.Datetime.from_string(sesi.start_date)
            end_date = fields.Datetime.from_string(sesi.end_date)
            sesi.duration = (end_date - start_date).days + 1

    course_id = fields.Many2one('training.course', string='Judul Kursus', required=True, ondelete='cascade', readonly=True, states={'draft': [('readonly', False)]})
    name = fields.Char(string='Nama', required=True, readonly=True, states={'draft': [('readonly', False)]})
    start_date = fields.Date(string='Tanggal', default=fields.Date.context_today, readonly=True, states={'draft': [('readonly', False)]})
    duration = fields.Float(string='Durasi', help='Jumlah Hari Training', default=3, readonly=True, states={'draft': [('readonly', False)]})
    seats = fields.Integer(string='Kursi', help='Jumlah Kuota Kursi', default=10, readonly=True, states={'draft': [('readonly', False)]})
    partner_id = fields.Many2one('res.partner', string='Instruktur', domain=['|', ('instructor', '=', True), ('category_id.name',
                                 'ilike', 'Pengajar')], default=default_partner_id, readonly=True, states={'draft': [('readonly', False)]})
    attendee_ids = fields.Many2many('training.attendee', 'session_attendee_rel', 'session_id', 'attendee_id', 'Peserta', readonly=True, states={'draft': [('readonly', False)]})
    end_date = fields.Date(string="Tanggal Selesai", compute='get_end_date', inverse='set_end_date', store=True, readonly=True, states={'draft': [('readonly', False)]})
    taken_seats = fields.Float(string="Kursi Terisi", compute='compute_taken_seats')
    attendees_count = fields.Integer(string="Jumlah Peserta", compute='get_attendees_count', store=True)
    color = fields.Integer('Color Index', default=0)
    level = fields.Selection(string='Tingkatan', related='course_id.level')
    state = fields.Selection([('draft', 'Draft'), ('open', 'Open'), ('done', 'Done')], string='Status', readonly=True, default='draft')

    def action_confirm(self):
        self.write({'state': 'open'})

    def action_cancel(self):
        self.write({'state': 'draft'})

    def action_close(self):
        self.write({'state': 'done'})

    def cron_expire_session(self):
        now = fields.Date.today()
        expired_ids = self.search([('end_date', '<', now), ('state', '=', 'open')])
        expired_ids.write({'state': 'done'})

    @api.depends('attendee_ids')
    def get_attendees_count(self):
        for sesi in self:
            sesi.attendees_count = len(sesi.attendee_ids)

    @api.constrains('seats', 'attendee_ids')
    def check_seats_and_attendees(self):
        for r in self:
            if r.seats < len(r.attendee_ids):
                raise ValidationError("Jumlah peserta melebihi kuota yang disediakan")

    @api.onchange('duration')
    def verify_valid_duration(self):
        if self.duration <= 0:
            self.duration = 1
            return {'warning': {'title': 'Perhatian', 'message': 'Durasi Hari Training Tidak Boleh 0 atau Negatif'}}

    


