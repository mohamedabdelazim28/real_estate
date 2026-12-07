from odoo import models, fields, exceptions

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    property_type = fields.Selection([
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
        ('house', 'House'),
        ('apartment', 'Apartment'),
        ('land', 'Land'),
        ('office', 'Office'),
        ('warehouse', 'Warehouse')
    ], string='Property Type', required= False)
    phone = fields.Char(required=True)
    tenant_created = fields.Boolean(string='Created from CRM')
    
    def toggle_active(self):
        res = super(CrmLead, self).toggle_active()
        for rec in self:
            rec.write({'description':'restored'})
            print("name:", rec.name)
            return res

    def create_tenant(self):
        tenant = self.env['real_estate.tenant'].create({
            'name': self.name,
            'property_type': self.property_type,
            'email': self.email_from,
            'phone': self.phone,
        })
        self.write({'tenant_created': True})
        return tenant
    
    def write(self,vals):
        if vals.get('expected_revenue') > 5000:
            vals['description'] = f"Expected Revenue : {vals['expected_revenue']}"
        else:
            raise exceptions.UserError("Expected Revenue must be greater than 5000") 
        return super(CrmLead, self).write(vals)   
    
        