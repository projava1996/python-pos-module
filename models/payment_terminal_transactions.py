from odoo import models, fields, api
import json
import logging

_logger = logging.getLogger(__name__)



class PaymentTerminalTransaction(models.Model):
    _name = 'payment.terminal.transaction'
    _description = 'Payment Terminal Transaction'
    _order = 'create_date desc'
    _rec_name = 'message_id'

    message_id = fields.Char('Message ID', required=True, index=True)
    pos_order_id = fields.Many2one('pos.order', 'POS Order')
    pos_payment_id = fields.Many2one('pos.payment', 'POS Payment')

    transaction_type = fields.Selection([
        ('SALE', 'Sale'),
        ('VOID', 'Void'),
        ('REFUND', 'Refund')
    ], string='Transaction Type', required=True)

    amount = fields.Float('Amount')
    currency = fields.Char('Currency')
    payment_method = fields.Selection([
        ('CASH', 'Cash'),
        ('CARD', 'Card'),
        ('QR', 'QR Code'),
        ('OCTOPUS', 'Octopus')
    ], string='Payment Method')

    status = fields.Selection([
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
        ('PENDING', 'Pending')
    ], string='Status', default='PENDING')

    terminal_transaction_id = fields.Char('Terminal Transaction ID')
    processor_reference_id = fields.Char('Processor Reference ID')
    original_message_id = fields.Char('Original Message ID')

    request_data = fields.Text('Request Data')
    response_data = fields.Text('Response Data')
    terminal_id = fields.Char("Terminal ID")
    merchant_id = fields.Char("Merchant ID")

    # Transaction result fields
    base_amount = fields.Float('Base Amount')
    change_due = fields.Float('Change Due')
    received_cash = fields.Float('Received Cash')
    trace_number = fields.Integer('Trace Number')
    batch_number = fields.Integer('Batch Number')
    trans_status = fields.Char('Transaction Status')
    response_code = fields.Char('Response Code')

    @api.model
    def create(self, vals):
        transaction = super().create(vals)

        if transaction.response_data:
            try:
                response = json.loads(transaction.response_data)

                transaction.write({
                    'base_amount': response.get('baseAmount', 0),
                    'trace_number': response.get('trace', 0),
                    'trans_status': response.get('tranStatus', ''),
                    'response_code': response.get('processorMessage', ''),  # Store processor error/message here
                    'terminal_id': response.get("cardData", {}).get("tid"),
                    'merchant_id': response.get("cardData", {}).get("mid"),
                })
            except Exception as e:
                _logger.exception("Parsing terminal transaction failed: %s", e)

        return transaction