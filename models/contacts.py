from odoo import models, fields
from odoo.addons.crm.populate.crm_lead import CrmLead

class Contact(models.Model):
    _inherit = 'res.partner'

    is_tenant = fields.Boolean(string='Is Tenant', default=False)

    partner_type = fields.Selection([
        ('owner', 'Owner'),
        ('tenant', 'Tenant'),
        ('agent', 'Agent'),
        ('buyer', 'Buyer'), 
        ('seller', 'Seller')
    ], string='Partner Type', required=True)
    phone = fields.Char(required=True)

    
    def toggle_active(self):
        res = super(Contact, self).toggle_active()
        for rec in self:
            rec.write({'comment':'restored'})
            return res