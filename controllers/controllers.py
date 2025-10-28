# controllers/main.py

from odoo import http
from odoo.http import request
import requests
import logging
import uuid
import json



_logger = logging.getLogger(__name__)

class FlocashProxy(http.Controller):

    @http.route('/flocash/transaction', type='json', auth='public')
    def proxy_flocash_transaction(self, **kwargs):
        _logger.info("Received Flocash Proxy Request: %s", kwargs)

        terminal_id = kwargs.get('terminalId')
        payload = kwargs.get('payload')

        if not terminal_id or not payload:
            return {'responseResult': 'FAILED', 'message': 'Missing payment_method_id or payload'}

        terminal_id = request.env['pos.payment.terminal'].sudo().browse(int(terminal_id))
        headers = terminal_id.get_headers()
        if not terminal_id.exists():
            return {'responseResult': 'FAILED', 'message': 'Invalid payment terminal'}
        if terminal_id.currency_id:
            _logger.info("Terminal info: %s", terminal_id.get_json_string())
            payload['currency'] = terminal_id.currency_id.name
            payload['posId'] = terminal_id.pos_id
        terminal_url = f"{terminal_id.ip_address}/v1/payment"

        try:
            response = requests.post(terminal_url, json=payload, headers=headers)
            _logger.info("Flocash raw response: %s", response.text)
            if response.status_code == 200:
                response_data = response.json()
                message_id = str(uuid.uuid4())

                # Save to payment.terminal.transaction
                payment_info = response_data.get("payment", {})
                tran_status = response_data.get("tranStatus") or payment_info.get("tranStatus")
                tran_id = response_data.get("tranId") or payment_info.get("tranId")
                processor_ref = response_data.get("processorReference") or payment_info.get("processorReference")

                # Create log record
                transaction = request.env['payment.terminal.transaction'].sudo().create({
                    'message_id': message_id,
                    'transaction_type': payload.get('tranType', 'SALE'),
                    'amount': payload.get('requestAmount', 0),
                    'currency': payload.get('currency', 'USD'),
                    'payment_method': payload.get('preferredInstrument', 'CARD'),
                    'request_data': json.dumps(payload),
                    'response_data': json.dumps(response_data),
                    'status': 'SUCCESS' if tran_status == 'APPROVED' else 'FAILED',
                    'terminal_transaction_id': tran_id,
                    'processor_reference_id': processor_ref,
                    'original_message_id': payload.get('originalMessageId'),
                })
                return {
                    **response_data,
                    'odoo_transaction_id': transaction.id,
                    'tranId': tran_id,
                }
            else:
                return {'responseResult': 'FAILED', 'message': str(response.reason)}


        except Exception as e:
            _logger.exception("Flocash request failed")
            message_id = str(uuid.uuid4())
            request.env['payment.terminal.transaction'].sudo().create({
                'message_id': message_id,
                'transaction_type': payload.get('tranType', 'SALE'),
                'amount': payload.get('requestAmount', 0),
                'currency': payload.get('currency', 'USD'),
                'payment_method': payload.get('preferredInstrument', 'CARD'),
                'request_data': json.dumps(payload),
                'response_data': json.dumps({'error': str(e)}),
                'status': 'FAILED',
            })
            return {'responseResult': 'FAILED', 'message': str(e)}
