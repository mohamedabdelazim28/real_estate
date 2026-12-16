from odoo import http
from odoo.http import request
from werkzeug.urls import url_quote
from odoo.addons.portal.controllers.portal import CustomerPortal

class PropertyController(http.Controller):
    
    @http.route('/properties/search', type='http', auth='public', website=True)
    def search_properties(self):
        from datetime import date
        
        properties = request.env['real_estate.property'].search([], limit=20)
        start = date(2024, 5, 1)
        end = date(2024, 5, 31)
        
        # This simulates what happens on a search page
        results = []
        for prop in properties:
            # available = prop.is_available_for_period(start, end)
            results.append({
                'property': prop,
                # 'available': available
            })
        
        return request.render('real_estate.property_search_results', {
            'results': results
        })
    
    @http.route('/properties', type='http', auth='public', website=True)
    def property_listing(self, **kw):
        """
        Main listing page - shows all available properties
        Real-world: This is your public-facing property search
        """
        # Get filter parameters from URL query string
        property_type = kw.get('property_type')
        city = kw.get('city')
        min_price = kw.get('min_price')
        max_price = kw.get('max_price')
        bedrooms = kw.get('bedrooms')
        
        # Build search domain
        domain = [('available', '=', True)]
        
        if property_type:
            domain.append(('property_type', '=', property_type))
        if min_price:
            domain.append(('price', '>=', float(min_price)))
        if max_price:
            domain.append(('price', '<=', float(max_price)))
        if bedrooms:
            domain.append(('bedrooms', '>=', int(bedrooms)))
        
        # Fetch properties (sudo for public access)
        Property = request.env['real_estate.property'].sudo()
        
        # Get filter options for dropdowns
        # Map selection values to mock objects for the template
        property_types_selection = Property._fields['property_type'].selection
        property_types = [{'id': k, 'name': v} for k, v in property_types_selection]
        properties = Property.search(domain)
        
        return request.render('real_estate.property_listing_page', {
            'properties': properties,
            'property_types': property_types,
            'search_filters': kw,  # Pass back for selected state
        })
    
    
    @http.route([
        '/property/<int:property_id>', 
        '/property/<int:property_id>/<slug>'
    ], type='http', auth='public', website=True)
    def property_detail(self, property_id, slug=None, **kw):
        """
        Single property detail page
        Real-world: Where users see photos, amenities, request viewings
        """
        Property = request.env['real_estate.property'].sudo()
        property_obj = Property.browse(property_id)
        
        if not property_obj.exists() or not property_obj.available:
            return request.redirect('/properties')
            
        # Generate correct slug
        correct_slug = url_quote(property_obj.name.lower().replace(' ', '-'))
        
        # Redirect if slug is missing or wrong
        if slug != correct_slug:
            return request.redirect(f'/property/{property_id}/{correct_slug}')
        
        # Get similar properties (same type, nearby price)
        similar_domain = [
            ('id', '!=', property_id),
            ('available', '=', True),
            ('property_type', '=', property_obj.property_type),
            ('price', '>=', property_obj.price * 0.8),
            ('price', '<=', property_obj.price * 1.2),
        ]
        similar_properties = Property.search(similar_domain, limit=4)
        
        return request.render('real_estate.property_detail_page', {
            'property': property_obj,
            'similar_properties': similar_properties,
        })
    
    
    @http.route('/property/<int:property_id>/request-viewing', 
                type='json', auth='public', methods=['POST'], csrf=False)
    def request_viewing(self, property_id, **kw):
        """
        AJAX endpoint for viewing request form
        Real-world: Captures leads without page reload
        """
        try:
            # Validate input
            name = kw.get('name')
            email = kw.get('email')
            phone = kw.get('phone')
            preferred_date = kw.get('preferred_date')
            message = kw.get('message', '')
            
            if not all([name, email, phone]):
                return {'success': False, 'error': 'Missing required fields'}
            
            # Create lead in CRM (if module installed)
            if request.env['ir.module.module'].sudo().search([
                ('name', '=', 'crm'), ('state', '=', 'installed')
            ]):
                request.env['crm.lead'].sudo().create({
                    'name': f'Property Viewing Request - {property_id}',
                    'type': 'opportunity',
                    'partner_name': name,
                    'email_from': email,
                    'phone': phone,
                    'description': f"""
                        Preferred Date: {preferred_date}
                        Message: {message}
                        Property ID: {property_id}
                    """,
                })
            
            # Send notification email to sales team
            property_obj = request.env['real_estate.property'].sudo().browse(property_id)
            template = request.env.ref('real_estate.email_template_viewing_request')
            template.sudo().send_mail(property_id, force_send=True)
            
            return {'success': True, 'message': 'Request submitted successfully'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}        

class RealEstatePortal(CustomerPortal):

    def _prepare_portal_layout_values(self):
        values = super(RealEstatePortal, self)._prepare_portal_layout_values()
        tenant = request.env['real_estate.tenant'].sudo().search([
            ('user_id', '=', request.env.user.id)
        ], limit=1)
        lease_count = 0
        if tenant:
            lease_count = request.env['real_estate.lease'].sudo().search_count([
                ('tenant_id', '=', tenant.id)
            ])
        values.update({
            'lease_count': lease_count,
            'tenant': tenant,
        })
        return values

    @http.route(['/my/leases', '/my/leases/page/<int:page>'], type='http', auth='user', website=True)
    def portal_my_leases(self, page=1, **kw):
        values = self._prepare_portal_layout_values()
        tenant = values.get('tenant')
        if not tenant:
            values.update({
                'leases': request.env['real_estate.lease'].sudo().browse(),
            })
            return request.render('real_estate.portal_my_leases', values)

        leases = request.env['real_estate.lease'].sudo().search([
            ('tenant_id', '=', tenant.id)
        ], order='start_date desc')
        values.update({
            'leases': leases,
        })
        return request.render('real_estate.portal_my_leases', values)

    # @http.route(['/my/payments', '/my/payments/page/<int:page>'], type='http', auth='user', website=True)
    # def portal_my_leases(self, page=1, **kw):
    #     values = self._prepare_portal_layout_values()
    #     tenant = values.get('tenant')
    #     if not tenant:
    #         values.update({
    #             'leases': request.env['real_estate.lease'].sudo().browse(),
    #         })
    #         return request.render('real_estate.portal_my_leases', values)

    #     leases = request.env['real_estate.lease'].sudo().search([
    #         ('tenant_id', '=', tenant.id)
    #     ], order='start_date desc')
    #     values.update({
    #         'leases': leases,
    #     })
    #     return request.render('real_estate.portal_my_leases', values)