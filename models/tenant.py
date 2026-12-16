from odoo import models, fields, api
from odoo.exceptions import ValidationError , AccessError


class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name asc'

    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True, tracking=True)
    email = fields.Char(string='Email', required=True, index=True, tracking=True)
    phone = fields.Char(string='Phone Number')
    mobile = fields.Char(string='Mobile Number')
    city = fields.Char(string='City')
    country = fields.Char(string='Country')
    gender = fields.Selection([('male', 'Male'), ('female', 'Female')], string='Gender')
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth', tracking=True)
    age = fields.Integer(string='Age', readonly=True)
    user_id = fields.Many2one('res.users', string='Related User', index=True)
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True, tracking=True)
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
        ], string='Property Type', required=True, tracking=True)


    lease_ids = fields.One2many('real_estate.lease', 'tenant_id', string='Leases')
    paid_amount = fields.Float(
    string='Paid Amount',
    compute='_compute_paid_amount',
)

    @api.depends('lease_ids.state', 'lease_ids.Total_Price')
    def _compute_paid_amount(self):
        for record in self:
            paid_leases = record.lease_ids.filtered(
                lambda l: l.state != 'active'
            )
            record.paid_amount = sum(paid_leases.mapped('Total_Price'))
    

    @api.onchange('date_of_birth')
    def _onchange_date_of_birth(self):
        if self.date_of_birth:
            self.age = fields.Date.today().year - self.date_of_birth.year
        else:
            self.age = 0

    @api.model
    def create(self, vals):
        if not vals.get('email') or not vals.get('email').strip():
            raise ValidationError("Email cannot be empty.")
        if vals.get('date_of_birth'):
            dob = fields.Date.to_date(vals['date_of_birth'])
            vals['age'] = fields.Date.today().year - dob.year
        return super(Tenant, self).create(vals)

    def write(self, vals):
        if 'email' in vals and (not vals.get('email') or not vals.get('email').strip()):
            raise ValidationError("Email cannot be empty.")
        if vals.get('date_of_birth'):
            dob = fields.Date.to_date(vals['date_of_birth'])
            vals['age'] = fields.Date.today().year - dob.year
        elif 'date_of_birth' in vals:
            vals['age'] = 0
        return super(Tenant, self).write(vals)

    def copy(self, default=None):
        default = dict(default or {})
        if self.property_type == 'villa':
            default['property_type'] = False
        else:
            default['notes'] = 'not villa'
            raise ValidationError("property type cannot be villa.")
        return super(Tenant, self).copy(default)

    
    def get_tenant_name(self):
        """Get tenant name"""
        for record in self:
            if not self.env.user.has_group('real_estate.group_tenant_manager'):
                raise AccessError("Only Property Managers can mark properties as available.")
            if record.active:
                record.write({"notes": f"{record.name} is an active tenant."})
            else:
                record.write({"notes": record.name})

    @api.onchange('property_type')
    def _onchange_property_type(self):
        for record in self:
           record.notes = f"property type is {record.property_type }"

    lease_count = fields.Integer(string='Lease Count', compute='_compute_lease_count')

    @api.depends('lease_ids')
    def _compute_lease_count(self):
        for record in self:
           record.lease_count = len(record.lease_ids)

    def action_view_leases(self):  
        action = self.env['ir.actions.actions']._for_xml_id('real_estate.action_lease')
        leases = self.lease_ids
        if len(leases) == 1:
            action['views'] = [(False, 'form')]
            action['res_id'] = leases.id
        else:
            action['domain'] = [('id', 'in', leases.ids)]
        action['context'] = {'default_tenant_id': self.id}
        return action


