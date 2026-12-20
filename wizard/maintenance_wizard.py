from odoo import models, fields, api

class MaintenanceRequestWizard(models.TransientModel):
    _name = 'maintenance.request.wizard'
    _description = 'Maintenance Request Wizard'
    
    lease_id = fields.Many2one('real_estate.lease', required=True)
    property_id = fields.Many2one('real_estate.property', related='lease_id.property_id', readonly=True)
    
    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    
    description = fields.Text(required=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)
    
    preferred_date = fields.Date()
    tenant_phone = fields.Char()
    assigned_to = fields.Many2one('res.users', string='Assigned To')
    
    def action_submit_request(self):
        self.ensure_one()
        
        maintenance_request = self.env['maintenance.request'].create({
            'property_id': self.property_id.id,
            'lease_id': self.lease_id.id,
            'issue_type': self.issue_type,
            'description': self.description,
            'urgency': self.urgency,
            'preferred_date': self.preferred_date,
            'tenant_phone': self.tenant_phone,
            'assigned_to': self.assigned_to.id,
            'state': 'submitted',
        })

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Request Submitted',
                'message': 'Your maintenance request has been submitted successfully and the manager has been notified.',
                'type': 'success',
                'sticky': False,
                'next': {'type': 'ir.actions.act_window_close'},
            },
        }