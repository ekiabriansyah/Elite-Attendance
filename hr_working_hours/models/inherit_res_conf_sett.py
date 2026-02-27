
from odoo import api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    work_time = fields.Float(string="Work Time", readonly=False)
    is_ramadhan = fields.Boolean(default= False)
    max_hours_work = fields.Float("Max Work Time")

    def set_values(self):
        res = super().set_values()
        self.env['ir.config_parameter'].set_param('hr_working_hours.work_time', self.work_time or 0)
        self.env['ir.config_parameter'].set_param('hr_working_hours.max_hours_work', self.max_hours_work or 0)
        return res

    @api.model
    def get_values(self):
        res = super(ResConfigSettings, self).get_values()
        res['work_time'] = self.env['ir.config_parameter'].sudo().get_param('hr_working_hours.work_time')
        res['max_hours_work'] = self.env['ir.config_parameter'].sudo().get_param('hr_working_hours.max_hours_work')
        # params = self.env['ir.config_parameter'].sudo()
        # type_leave = params.get_param('mirae_attendance.type_leave')
        # res.update(
        #     type_leave=int(type_leave),
        # )
        return res
