/** @odoo-module **/

import { _t } from "@web/core/l10n/translation";
import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import { patch } from "@web/core/utils/patch";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { rpc } from "@web/core/network/rpc";
import { reactive } from "@odoo/owl";


patch(PaymentScreen.prototype, {

    setup() {
        super.setup(...arguments);
        this.state = reactive({
            selectedTerminal: "",
            terminalsForSelectedMethod: [],
            activePaymentMethod: null,
        });
    },
    async addNewPaymentLine(paymentMethod) {
        // If method has terminals
        debugger;
        if (paymentMethod.flocash_payment_terminal && paymentMethod.terminal_ids?.length) {
            this.state.terminalsForSelectedMethod = paymentMethod.terminal_ids;
            this.state.activePaymentMethod = paymentMethod;
            this.state.selectedTerminal = "";
            return await super.addNewPaymentLine(...arguments);
        } else {
            await super.addNewPaymentLine(paymentMethod);
        }
    },
    async validateOrder(isForceValidate) {
        const order = this.pos.get_order();
        const paymentline = order.get_selected_paymentline();
        if (!paymentline) {
            this.env.services.dialog.add(AlertDialog, {
                title: _t("No Payment Line"),
                body: _t("Please Select a payment line before validating the order."),
            });
            return;
        }
        const pm = paymentline.payment_method_id;

        if (pm.flocash_payment_terminal) {
            try {
                debugger;
                if (!this.state.selectedTerminal) {
                    this.env.services.dialog.add(AlertDialog, {
                        title: _t("Terminal not selected"),
                        body: _t("Please select a payment terminal before validating the order."),
                    });
                    return;
                }

                debugger;
                paymentline.set_payment_status("waitingCard");
                const orderName = order.name || `POS_${Date.now()}`;
                const posId = orderName.replace(/\s+/g, '_').replace(/\//g, '-');
                const messageId = `msg_${Date.now()}`;


                const payload = {
                    messageId: messageId,
                    tranType: "SALE",
                    requestAmount: paymentline.amount,
                    preferredInstrument: "CARD",
                };
                if (order._isRefundOrder()) {
                    payload.tranType = "REFUND";
                    payload.requestAmount = Math.abs(paymentline.amount);

                    // Get the original refunded line
                    const refundedLine = order.lines.find(
                        (l) => l.refunded_orderline_id
                    );
                    if (refundedLine) {
                        const originalOrderId = refundedLine.refunded_orderline_id.order_id.id;
                        // Fetch original order's flocash transaction ID
                        const originalOrder = await rpc('/web/dataset/call_kw/pos.order/read',{
                            model: 'pos.order',
                            method: 'read',
                            args: [[originalOrderId], ['terminal_transaction_id']],
                            kwargs: {},
                        });
                        debugger;
                        if (originalOrder && originalOrder[0]?.terminal_transaction_id) {
                            payload.tranId = originalOrder[0].terminal_transaction_id;
                        } else {
                            console.warn("⚠️ Original order has no Flocash transaction ID");
                        }
                    }
                }
                 else {
                    payload.tranType = "SALE";
                }
                debugger;
                const result = await rpc("/flocash/transaction", {
                    payment_method_id: pm.id,
                    terminalId: this.state.selectedTerminal,
                    payload: payload,
                });
                const status = result?.tranStatus || result?.payment?.tranStatus;
                const isApproved = status === "APPROVED";
                if (isApproved) {
                    paymentline.set_payment_status("done");
                    await super.validateOrder(...arguments);
                    debugger;
                    if (result?.odoo_transaction_id) {
                        await rpc('/web/dataset/call_kw/pos.order/write', {
                            model: 'pos.order',
                            method: 'write',
                            args: [[order.id], { flocash_transaction_id: result.odoo_transaction_id }],
                            kwargs: {},
                        });
                    }
                } else {
                    paymentline.set_payment_status("retry");
                    this.env.services.dialog.add(AlertDialog, {
                        title: _t("Flocash Payment Failed"),
                        body: result?.message || result?.payment?.message || _t("Transaction was not approved."),
                    });
                }
            } catch (error) {
                paymentline.set_payment_status("retry");
                this.env.services.dialog.add(AlertDialog, {
                    title: _t("Flocash Error"),
                    body: error.message || _t("Error during communication with terminal."),
                });
            }
        } else {
            await super.validateOrder(...arguments);
        }
    },

    async sendPaymentRequest(line) {
        debugger;
        const isFlocashCard = line.payment_method_id.flocash_payment_terminal && !line.payment_method_id.use_payment_terminal;
        debugger;
        if (isFlocashCard) {
            debugger;
            console.log("Flocash card detected, bypassing terminal flow and validating order directly...");
            this.validateOrder(false);
            return;  // Skip super
        }

        // Normal payment flow for other methods
        await super.sendPaymentRequest(line);
    },
});
