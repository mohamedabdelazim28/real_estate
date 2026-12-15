from odoo import http
from odoo.http import request


class TenantController(http.Controller):

    @http.route('/tenant', type='http', auth='public', website=True)
    def tenant_listing(self, **kw):
        Tenant = request.env['real_estate.tenant'].sudo()
        tenants = Tenant.search([('active', '=', True)])

        type_labels = dict(Tenant._fields['property_type'].selection)

        return request.render('real_estate.tenant_listing_page', {
            'tenants': tenants,
            'type_labels': type_labels,
        })