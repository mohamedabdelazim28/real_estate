from odoo import models , fields , api

class PaymentMethods(models.Model):
    _name = 'payment.methods'

    name = fields.Char(string='name', required=True, default='New')

class LeasePayment(models.Model):
    _name = 'lease.payment'
    _description = 'Lease Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'due_date desc, id desc'
    
    name = fields.Char(string='Lease Reference', required=True, readonly=True, default='New')
    lease_id = fields.Many2one('real_estate.lease', string='Lease', required=True, ondelete='cascade' ,  domain="[('state', '=', ['active'])]" ) 
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)
    notes = fields.Text(string='Notes')
    payment_methods_id = fields.Many2one('payment.methods', string='Payment Methods',)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('lease.payment') or 'New'
        return super().create(vals_list)
            