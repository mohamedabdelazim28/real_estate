from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import timedelta

class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Property Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char()
    property_id = fields.Many2one(related='lease_id.property_id', store=True)
    lease_id = fields.Many2one('real_estate.lease' , domain="[('state', '=', ['active'])]")
    tenant_id = fields.Many2one(related='lease_id.tenant_id', store=True)
    
    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    description = fields.Text(required=True, tracking=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', tracking=True)
    
    assigned_to = fields.Many2one('res.users', string='Assigned To')
    scheduled_date = fields.Date()
    completion_date = fields.Date()
    actual_cost = fields.Float()
    total_cost = fields.Float(compute='_compute_total_cost', string='Total Cost')
    preferred_date = fields.Date(string='Preferred Maintenance Date')
    tenant_phone = fields.Char(string='Tenant Contact Phone')


    
    @api.depends('actual_cost')
    def _compute_total_cost(self):
        for record in self:
            record.total_cost = record.actual_cost * 1.3

    def _check_scheduled_date_vals(self, vals):
        scheduled = vals.get('scheduled_date')
        if scheduled:
            if fields.Date.to_date(scheduled) <= fields.Date.context_today(self):
                raise ValidationError("Scheduled date must be after today.")

    def write(self, vals):
        self._check_scheduled_date_vals(vals)
        return super().write(vals)

    # @api.model
    # def write(self, vals):
    #     for record in self:
    #         scheduled_date = vals.get('scheduled_date', record.scheduled_date)
    #         scheduled_date = fields.Date.to_date(scheduled_date)
    #         if scheduled_date <= fields.Date.today():
    #             raise UserError("Scheduled date cannot be today or in the past.")
    #     return super().write(vals)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._check_scheduled_date_vals(vals)
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'real_estate.maintenance.request') or 'New'
        return super().create(vals_list)
    
    def _cron_auto_complete_task(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        tomorrow = today + timedelta(days=1)
        not_completed_tasks = self.search([
            ('state', '!=','done'),
        ])
        for task in not_completed_tasks:
            if task.scheduled_date:
                if task.scheduled_date < today:
                    task.write({'state' : 'done'})
            else:
                task.write({'scheduled_date' : tomorrow})

    def _cron_send_maintenance_requests_email(self):
        """Send daily email to each maintenance user with tomorrow's assigned requests."""
        today = fields.Date.today()
        tomorrow = today + timedelta(days=1)
        template = self.env.ref(
            'real_estate.email_template_maintenance_requests', raise_if_not_found=False
        )
        if not template:
            return

        tomorrow_requests = self.search([
            ('assigned_to', '!=', False),
            ('scheduled_date', '=', tomorrow),
            ('state', 'not in', ['done', 'cancelled']),
        ])
        issue_labels = dict(self._fields['issue_type'].selection)

        for user in tomorrow_requests.mapped('assigned_to'):
            user_requests = tomorrow_requests.filtered(lambda r: r.assigned_to == user)
            recipient_email = user.email or user.partner_id.email
            if not recipient_email:
                for req in user_requests:
                    req.message_post(
                        body=f"Could not send email to {user.name}: no email address."
                    )
                continue

            template.with_context(
                requests=user_requests,
                tomorrow=tomorrow,
                issue_labels=issue_labels,
            ).send_mail(user.id, force_send=True)

            for req in user_requests:
                req.message_post(body=f"email sent to {user.name}")