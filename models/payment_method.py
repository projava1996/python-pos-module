from odoo import models, fields, api


class PosPaymentMethodInheritZ(models.Model):
    _inherit = 'pos.payment.method'

    flocash_payment_terminal = fields.Boolean('Is Flocash Terminal',default=False,help='Use Flocash payment terminal for this payment method')
    terminal_ids = fields.One2many('pos.payment.terminal', 'payment_method_id', string='POS Terminals')

    @api.model
    def _load_pos_data_fields(self, config_id):
        params = super()._load_pos_data_fields(config_id)
        params += ['flocash_payment_terminal', 'terminal_ids']
        return params