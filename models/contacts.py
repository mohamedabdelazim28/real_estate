from odoo import models, fields

class Contact(models.Model):
    _inherit = 'res.partner'

    partner_type = fields.Selection([
        ('owner', 'Owner'),
        ('tenant', 'Tenant'),
        ('agent', 'Agent'),
        ('buyer', 'Buyer'), 
        ('seller', 'Seller')
    ], string='Partner Type', required=True)
    phone = fields.Char(required=True)

    
