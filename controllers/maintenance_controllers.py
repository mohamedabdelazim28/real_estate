from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class MaintenancePortal(CustomerPortal):

    def _is_maintenance_user(self):
        user = request.env.user
        maintenance_user = request.env.ref(
            'real_estate.user_maintenance_portal', raise_if_not_found=False
        )
        if maintenance_user and user.id == maintenance_user.id:
            return True
        return (user.name or '').strip().lower() == 'maintenance user'

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'maintenance_count' in counters:
            values['maintenance_count'] = request.env['maintenance.request'].sudo().search_count([
                ('assigned_to', '=', request.env.user.id),
            ])
        return values

    def _prepare_portal_layout_values(self):
        values = super()._prepare_portal_layout_values()
        maintenance_count = request.env['maintenance.request'].sudo().search_count([
            ('assigned_to', '=', request.env.user.id),
        ])
        values.update({
            'maintenance_count': maintenance_count,
            'is_maintenance_user': self._is_maintenance_user() or maintenance_count > 0,
        })
        return values

    @http.route(['/my/maintenance', '/my/maintenance/page/<int:page>'], type='http', auth='user', website=True)
    def portal_my_maintenance_requests(self, page=1, **kw):
        values = self._prepare_portal_layout_values()
        MaintenanceRequest = request.env['maintenance.request'].sudo()
        maintenance_requests = MaintenanceRequest.search(
            [('assigned_to', '=', request.env.user.id)],
            order='id desc',
        )
        urgency_labels = dict(MaintenanceRequest._fields['urgency'].selection)
        values.update({
            'maintenance_requests': maintenance_requests,
            'urgency_labels': urgency_labels,
            'page_name': 'maintenance_requests',
        })
        return request.render('real_estate.portal_my_maintenance_requests', values)
