from odoo import models, fields, api
from odoo.exceptions import AccessError


class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property' 


    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)    
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True , readonly=True) 
    square_feet = fields.Float(string='Square Feet', required=True)
    agent_id = fields.Many2one("res.users", string="Agent", default=lambda self: self.env.user)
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

    lease_ids = fields.One2many('real_estate.lease', 'property_id', string='Leases')   
    total_revnue = fields.Float(
        string="Total Revenue",
        compute='_compute_revenue'
    )

    @api.depends('lease_ids.state', 'lease_ids.Total_Price')
    def _compute_revenue(self):
        for record in self:
            active_leases = record.lease_ids.filtered(
                lambda l: l.state != 'expired' and l.state != 'cancelled'
            )
            record.total_revnue = sum(active_leases.mapped('Total_Price'))
    

    def mark_as_available(self):
        """Mark property as available"""
        if not self.env.user.has_group('real_estate.group_property_manager'):
            raise AccessError("Only Property Managers can mark properties as available.")
        for record in self:
            record.write({'available': True})
    
    
    def mark_as_unavailable(self):
            """Mark property as unavailable"""
            for record in self:
                record.write({'available': False, 
                            #   'description': record.name
                                'description': f"'{record.name} is now unavailable."
                              })

    def get_available_properties(self):
        available_properties = self.search([('available', '=', True)])
        print("available_properties:" , available_properties.mapped('name'))
        for record in available_properties:
            record.write({'description': available_properties.mapped('name')})

    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'price': False,
        })
        return super().copy(default)        
