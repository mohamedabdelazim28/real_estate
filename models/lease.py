from odoo import models, fields, api
from odoo.exceptions import UserError


class Lease(models.Model):
    _name = 'real_estate.lease'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Property Lease Agreement'

    name = fields.Char(string='Lease Reference', required=True, copy=False , default='New')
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

    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True)


    start_date = fields.Date(string='Start Date', readonly=True)
    end_date = fields.Date(string='End Date', required=True)
    duration_months = fields.Integer(string='Duration (Months)', compute='_compute_duration', store=True)
    monthly_rent = fields.Float(string='Monthly Rent', required=True)
    deposit_paid = fields.Float(string='Deposit Paid')
    Total_Price = fields.Integer(string='total price ', compute='_compute_Total_Price', store=True)
    Total_Payments = fields.Integer(string='total payments ', compute='_compute_Total_Payments', store=True)
    is_active = fields.Boolean(string='Currently Active', compute='_compute_is_active')
    payment_ids = fields.One2many('lease.payment', 'lease_id', string='Payments')
    next_payment_date = fields.Date(string='Next Payment Date')
    last_reminder_sent = fields.Date(string='Last Reminder Sent', readonly=True)
    

    notes = fields.Text(string='Notes')
    created_by = fields.Many2one(
        'res.users',
        string='Created By',
        default=lambda self: self.env.user,
        readonly=True,
        copy=False
    )

    @api.model_create_multi
    def create(self, vals_list):
        user = self.env.user
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.lease') or 'New'

            property_record = self.env['real_estate.property'].browse(vals.get('property_id'))
            tenant_record = self.env['real_estate.tenant'].browse(vals.get('tenant_id'))

            vals['start_date'] = fields.Date.today()
            vals['monthly_rent'] = property_record.price

            if user.has_group('real_estate.group_lease_manager'):
                vals['deposit_paid'] = property_record.price * 0.2
            elif user.has_group('real_estate.group_lease_user'):
                vals['deposit_paid'] = property_record.price * 0.1

            vals['notes'] = f"{property_record.name} | {tenant_record.name}"
        return super().create(vals_list)

    
    @api.depends('start_date', 'end_date')
    def _compute_duration(self):
        """Calculate lease duration in months"""
        for record in self:
            if record.start_date and record.end_date:
                duration = record.end_date - record.start_date
                record.duration_months = int(duration.days / 30)
            else:
                record.duration_months = 0


    @api.depends('payment_ids', 'payment_ids.amount')
    def _compute_Total_Payments(self):
        for record in self:
            record.Total_Payments = sum(record.payment_ids.mapped('amount'))

    @api.depends('duration_months', 'monthly_rent')
    def _compute_Total_Price(self):
            """Calculate lease total price in"""
            for record in self:
                if record.duration_months and record.monthly_rent:
                    total = record.monthly_rent * record.duration_months
                    record.Total_Price = round(total)
                else:
                    record.Total_Price = 0

    @api.depends('start_date', 'end_date', 'state')
    def _compute_is_active(self):
        """Check if lease is currently active"""
        today = fields.Date.today()
        for record in self:
            if record.state == 'active' and record.start_date and record.end_date:
                record.is_active = record.start_date <= today <= record.end_date
            else:
                record.is_active = False
          

    def mark_as_draft(self):
        """Mark Lease as Draft"""
        for record in self:
            record.state='draft'    
    
    def mark_as_active(self):
        """Mark lease as available"""
        for record in self:
            record.state='active'
    
    def mark_as_risk(self):
        """Mark property as available"""
        for record in self:
            record.state='at_risk'

    def mark_as_expired(self):
        """Mark Lease as Expired"""
        for record in self:
            record.state='expired'

    def mark_as_cancelled(self):
        """Mark Lease as Cancelled"""
        for record in self:
            record.state='cancelled'

    def get_tenant_name(self):
        for record in self:
            record.write({'notes': record.tenant_id.name})

    def unlink(self):
        for record in self:
            if record.state == 'active':
                raise UserError("You cannot delete an active lease!")

        return super().unlink()

    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'state': 'draft',
            'start_date': False,
        })

        return super().copy(default)


    def action_register_payment(self):
        self.ensure_one()
        action = self.env['ir.actions.actions']._for_xml_id('real_estate.action_payment_wizard')
        action['context'] = {'default_lease_id': self.id}
        return action


    def send_reminder_email(self):
        template_xml_id = 'real_estate.email_template_payment_upcoming'
        if not template_xml_id:
            return
            
        template = self.env.ref(template_xml_id, raise_if_not_found=False)
        if not template:
            return

        for lease in self:
            if not lease.tenant_id.email:
                lease.message_post(body="Could not send reminder: Tenant has no email.")
                continue
            template.send_mail(lease.id, force_send=True)
            lease.last_reminder_sent = fields.Date.today()

    def _cron_auto_expire_leases(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        expired_leases = self.search([
            ('end_date', '<', today),
        ])
        for lease in expired_leases:
            lease.write({'state': 'expired'})
  