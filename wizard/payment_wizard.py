from odoo import models, fields, api


class PaymentWizard(models.TransientModel):
    _name = 'payment.wizard'
    _description = 'Payment Wizard'

    lease_id = fields.Many2one('real_estate.lease', required=True , readonly=True )
    due_date = fields.Date(required=True, default=fields.Date.today)
    amount = fields.Float(string='Amount Due', required=True)
    payment_date = fields.Date()
    payment_methods_id = fields.Many2one('payment.methods', string='Payment Methods')
    notes = fields.Text()
    

    @api.onchange('lease_id')
    def _onchange_lease_id(self):
        if self.lease_id:
            self.amount = self.lease_id.monthly_rent

    def action_submit_payment(self):
        self.ensure_one()
        lease_payment = self.env['lease.payment'].create({
            'lease_id': self.lease_id.id,
            'due_date': self.due_date,
            'amount': self.amount,
            'payment_date': self.payment_date,
            'payment_methods_id': self.payment_methods_id.id,
            'notes': self.notes,
        })


        return {
            'type': 'ir.actions.act_window',
            'res_model': 'lease.payment',
            'res_id': lease_payment.id,
            'views': [(False, 'form')],
            'target': 'current',
        }