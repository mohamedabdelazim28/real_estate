from odoo import models, fields, api
from odoo.exceptions import UserError
class Lease(models.Model):
    _name = 'real_estate.lease'
    _description = 'Property Lease Agreement'
    
    name = fields.Char(string='Lease Reference', required=True, readonly=True, default='New')
    property_id = fields.Many2one(
        'real_estate.property',
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True,
        tracking=True
    )
    tenant_id = fields.Many2one(
        'real_estate.tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        index=True,
        tracking=True
    )
    start_date = fields.Date(string='Start Date')
    end_date = fields.Date(string='End Date', required=True)
    monthly_rent = fields.Float(string='Monthly Rent', required=True)
    security_deposit = fields.Float(
        string='Security Deposit',
        compute='_compute_security_deposit',
        store=True )
    available = fields.Boolean(string='Available', default=True, index=True) 
    description = fields.Text(string='Description')
    _inherit = ['mail.thread', 'mail.activity.mixin']
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
    ], string='Status', default='draft', required=True)

    def mark_as_draft(self):
        """Mark lease as draft"""
        for record in self:
            record.write({'state': 'draft'})

    def mark_as_active(self):
        """Mark lease as active"""
        for record in self:
            record.write({'state': 'active'})

    def mark_as_at_risk(self):
        """Mark lease as at risk"""
        for record in self:
            record.write({'state': 'at_risk'})

    # def mark_as_expired(self):
    #     """Mark lease as expired"""
    #     for record in self:
    #         record.write({'state': 'expired'})

    def get_tenant_name(self):
        """Return the name of the tenant"""
        for record in self:
            if record.tenant_id:
                 record.write({'description': record.tenant_id.name})
            else:
                record.write({'description': "No tenant assigned"})

    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'state': 'draft',
            'reservation_time': False,
        })
        return super().copy(default)


    @api.model
    def create(self, vals):
        """Override create to generate lease reference"""
        # if vals.get('name', 'New') == 'New':
        vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.lease')
        vals['start_date'] = fields.Date.today()
        
        property_id = self.env['real_estate.property'].browse(vals.get('property_id')) 
        tenant_id = self.env['real_estate.tenant'].browse(vals.get('tenant_id'))
        vals["monthly_rent"] = property_id.price
        vals["description"] = (
            f"property: {property_id.name}\n"
            f"property price: {property_id.price}\n"
            f"tenant: {tenant_id.name}\n"
        )
        return super(Lease, self).create(vals)

    @api.depends('monthly_rent')
    def _compute_security_deposit(self):
      for record in self:
        record.security_deposit = record.monthly_rent * 0.10