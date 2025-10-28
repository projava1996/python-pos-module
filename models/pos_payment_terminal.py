# models/pos_payment_terminal.py
from odoo import models, fields,api
import json


class PosPaymentTerminal(models.Model):
    _name = 'pos.payment.terminal'
    _description = 'POS Payment Terminal'
    _inherit = 'pos.load.mixin'

    name = fields.Char("Name", required=True)
    pos_id = fields.Char("Terminal ID")
    site_code = fields.Char("Site Code", required=True, help="Used for X-pos-site header value")
    ip_address = fields.Char("Url", required=True)
    currency_id = fields.Many2one('res.currency', string='Currency',
                    help="Forces all journal items in this account to have a specific currency (i.e. bank journals). If no currency is set, entries can use any currency.")
    payment_method_id = fields.Many2one('pos.payment.method', string='Payment Method')

    @api.model
    def _load_pos_data_fields(self, config_id):
        params = super()._load_pos_data_fields(config_id)
        params += ['name','pos_id','ip_address','site_code','currency_id','payment_method_id']
        return params

    def get_headers(self):
        """Generate the X-pos-site header dynamically"""
        return {"X-pos-site": f"{self.pos_id}.{self.site_code}"}

    def get_json_string(self):
        return json.dumps({
            'name': self.name,
            'pos_id': self.pos_id,
            'site_code': self.site_code,
            'ip_address': self.ip_address,
            'currency_id': self.currency_id.name,
            'payment_method_id': self.payment_method_id.id,
        })
