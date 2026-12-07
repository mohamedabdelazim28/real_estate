from odoo import models, fields, api

class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _order = 'name asc'

    def get_tenant_name(self):
        """Get tenant name"""
        for record in self:
            if record.active:
                record.write({"notes": f"{record.name} is an active tenant."})
            else:
                record.write({"notes": record.name })
    
    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True)
    email = fields.Char(string='Email', required=True, index=True)
    phone = fields.Char(string='Phone Number')
    mobile = fields.Char(string='Mobile Number')
    city = fields.Char(string='City')
    country = fields.Char(string='Country')
    gender = fields.Selection([('male', 'Male'), ('female', 'Female')], string='Gender')
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth')
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)
    property_type = fields.Selection([
            ('apartment', 'Apartment'),
            ('house', 'House'),
            ('condo', 'Condo'),
            ('townhouse', 'Townhouse'),
            ('villa', 'Villa'),
            ('commercial', 'Commercial'),
            ('land', 'Land'),
            ('office', 'Office'),
            ('warehouse', 'Warehouse')
        ], string='Property Type', required=True) 


