from odoo import models, fields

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

    def toggle_active(self):
        res = super(CrmLead, self).toggle_active()
        for rec in self:
            rec.write({'description':'restored'})
            print("name:", rec.name)
            return res
