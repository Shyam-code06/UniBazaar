from odoo import http
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.http import request
from odoo.tools.binary import BinaryBytes
from odoo.addons.website.controllers.main import Website


class CampusWebsite(Website):
    @http.route("/", type="http", auth="public", website=True, sitemap=True)
    def index(self, **kw):
        """Render the Campus Marketplace public landing page."""
        is_logged_in = not request.env.user._is_public()
        return request.render(
            "campus_market.landing_page",
            {"is_logged_in": is_logged_in},
        )

    @http.route("/campus/go", type="http", auth="user", website=True)
    def go_to_app(self, **kw):
        """Route internal users to backend and portal students to /marketplace."""
        if request.env.user.has_group("base.group_user"):
            return request.redirect("/odoo")
        return request.redirect("/marketplace")

    @http.route("/marketplace", type="http", auth="user", website=True)
    def marketplace_list(self, category_id=None, q=None, mine=None, **kw):
        """Browse available listings or the current user's own listings."""
        domain = [("seller_id", "=", request.env.user.id)] if mine else [("state", "=", "available")]
        selected_category = int(category_id) if (category_id and category_id.isdigit()) else None
        if selected_category:
            domain.append(("category_id", "=", selected_category))
        if q:
            domain.append(("name", "ilike", q.strip()))

        listings = request.env["market.listing"].search(domain, order="id desc")
        categories = request.env["market.category"].search([])
        # Portal users cannot query all res.users directly; pass display names safely.
        seller_names = {item.id: item.sudo().seller_id.name for item in listings}
        return request.render(
            "campus_market.portal_marketplace_list",
            {
                "listings": listings,
                "categories": categories,
                "selected_category": selected_category,
                "search_query": q or "",
                "mine": bool(mine),
                "seller_names": seller_names,
            },
        )

    @http.route("/marketplace/new", type="http", auth="user", website=True, methods=["GET", "POST"])
    def marketplace_new(self, **post):
        """Create a new campus marketplace listing from the website."""
        categories = request.env["market.category"].search([])
        error = None
        if request.httprequest.method == "POST":
            try:
                title = (post.get("name") or "").strip()
                if not title:
                    raise ValueError("Title is required.")
                price = float(post.get("price") or 0)
                if price <= 0:
                    raise ValueError("Asking price must be greater than 0.")

                vals = {
                    "name": title,
                    "price": price,
                    "condition": post.get("condition") or False,
                    "is_negotiable": bool(post.get("is_negotiable")),
                    "description": post.get("description") or "",
                    "category_id": int(post["category_id"]) if post.get("category_id") else False,
                }
                image_file = post.get("image")
                if image_file and hasattr(image_file, "read"):
                    raw = image_file.read()
                    if raw:
                        vals["image"] = BinaryBytes(raw)
                listing = request.env["market.listing"].create(vals)
                return request.redirect(f"/marketplace/{listing.id}")
            except (ValueError, ValidationError, UserError, AccessError) as exc:
                error = str(exc)

        return request.render(
            "campus_market.portal_marketplace_new",
            {"categories": categories, "error": error},
        )

    @http.route("/marketplace/<int:listing_id>", type="http", auth="user", website=True)
    def marketplace_detail(self, listing_id, error=None, **kw):
        """Show listing details, offers, and buyer/seller actions."""
        listing = request.env["market.listing"].browse(listing_id)
        try:
            if not listing.exists():
                return request.not_found()
            listing.check_access("read")
        except AccessError:
            return request.not_found()

        is_seller = listing.seller_id.id == request.env.user.id
        seller_name = listing.sudo().seller_id.name
        offer_buyers = {offer.id: offer.sudo().partner_id.name for offer in listing.offer_ids}
        my_offers = listing.offer_ids.filtered(
            lambda o: o.partner_id.id == request.env.user.partner_id.id
        )
        return request.render(
            "campus_market.portal_marketplace_detail",
            {
                "listing": listing,
                "is_seller": is_seller,
                "seller_name": seller_name,
                "offer_buyers": offer_buyers,
                "my_offers": my_offers,
                "error": error,
            },
        )

    @http.route("/marketplace/<int:listing_id>/offer", type="http", auth="user", website=True, methods=["POST"])
    def marketplace_make_offer(self, listing_id, **post):
        """Submit a buyer offer on an available listing."""
        try:
            price = float(post.get("price") or 0)
            if price <= 0:
                raise ValueError("Offer price must be greater than 0.")
            request.env["market.offer"].create({
                "listing_id": listing_id,
                "partner_id": request.env.user.partner_id.id,
                "price": price,
            })
            return request.redirect(f"/marketplace/{listing_id}")
        except (ValueError, ValidationError, UserError, AccessError) as exc:
            return self.marketplace_detail(listing_id, error=str(exc))
    
    @http.route("/marketplace/offer/<int:offer_id>/accept", type="http", auth="user", website=True, methods=["POST"])
    def marketplace_accept_offer(self, offer_id, **post):
        """Accept an offer on the seller's listing."""
        offer = request.env["market.offer"].browse(offer_id)
        if not offer.exists():
            return request.redirect("/marketplace")
        listing_id = offer.listing_id.id
        try:
            offer.action_accept()
            return request.redirect(f"/marketplace/{listing_id}")
        except (ValidationError, UserError, AccessError) as exc:
            return self.marketplace_detail(listing_id, error=str(exc))

    @http.route("/marketplace/offer/<int:offer_id>/refuse", type="http", auth="user", website=True, methods=["POST"])
    def marketplace_refuse_offer(self, offer_id, **post):
        """Refuse (delete) an offer on the seller's listing."""
        offer = request.env["market.offer"].browse(offer_id)
        if not offer.exists():
            return request.redirect("/marketplace")
        listing_id = offer.listing_id.id
        try:
            offer.action_refuse()
            return request.redirect(f"/marketplace/{listing_id}")
        except (ValidationError, UserError, AccessError) as exc:
            return self.marketplace_detail(listing_id, error=str(exc))

    @http.route("/marketplace/<int:listing_id>/cancel", type="http", auth="user", website=True, methods=["POST"])
    def marketplace_cancel_listing(self, listing_id, **post):
        """Cancel an available listing."""
        listing = request.env["market.listing"].browse(listing_id)
        if not listing.exists():
            return request.redirect("/marketplace")
        try:
            listing.action_cancel()
            return request.redirect(f"/marketplace/{listing_id}")
        except (ValidationError, UserError, AccessError) as exc:
            return self.marketplace_detail(listing_id, error=str(exc))
