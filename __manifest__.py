# -*- coding: utf-8 -*-
{
    'name': "real_estate",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'crm', 'mail' , 'website' , 'portal' , 'base_automation'],

    # always loaded
    'data': [
        'security/security.xml',
        'data/website_menu_data.xml',
        'data/mail_template_data.xml',
        'data/lease_automation.xml',
        'security/ir.model.access.csv',
        'data/data.xml',
        'views/views.xml',
        'views/templates.xml',
        'views/contact_views.xml',
        'views/crm_lead_views.xml',
        'views/property_views.xml',
        'views/tenant_views.xml',
        'wizard/maintenance_wizard.xml',
        'wizard/payment_wizard.xml',
        'views/lease_views.xml',
        'views/lease_payment.xml',
        'views/payment_methods.xml',
        'views/property_templates.xml',
        'views/tenant_templates.xml',
        'views/payment_portal.xml',
        'views/maintenance_request.xml',
        'views/maintenance_portal.xml',
        'views/portal_templates.xml',
        'views/menu.xml',
        
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

