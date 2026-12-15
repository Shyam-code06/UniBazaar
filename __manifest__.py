{
    "name": "Campus Marketplace",
    "summary": "Buy and sell used items with other students",
    "author": "Campus Marketplace Tutorial",
    "depends": ["base", "mail", "website", "auth_signup"],
    "data": [
        "security/ir.access.csv",
        "views/market_listing_views.xml",
        "views/market_category_views.xml",
        "views/market_tag_views.xml",
        "views/market_menus.xml",
        "views/website_templates.xml",
    ],
    "assets": {
        "web.assets_frontend": [
            "campus_market/static/src/css/landing.css",
        ],
    },
    "application": True,
    "license": "LGPL-3",
}
