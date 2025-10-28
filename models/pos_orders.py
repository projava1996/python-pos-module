from odoo import fields, models,api

class PosOrder(models.Model):
    _inherit = 'pos.order'

    flocash_transaction_id = fields.Many2one(
        'payment.terminal.transaction',
        string="Flocash Transaction",
    )

    terminal_transaction_id = fields.Char(
        related="flocash_transaction_id.terminal_transaction_id",
        string="Flocash Terminal Transaction",
        store=True,
        readonly=True,
    )
