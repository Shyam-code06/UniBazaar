# Campus Marketplace (`campus_market`)

A peer-to-peer student marketplace built on the **Odoo 20.0 Framework** where students can register, post used items (books, electronics, cycles, hostel essentials), browse and filter listings, and negotiate offers through a dedicated web storefront as well as Odoo's backend management interface.

---

## Odoo Framework & Tech Stack

This project is structured as a custom **Odoo 20.0** addon module (`campus_market`) using Odoo's full-stack architecture:

- **Framework:** Odoo 20.0 (Community) + PostgreSQL
- **ORM & Business Logic:** Python (`odoo.models.Model`, computed fields with `@api.depends`, `@api.constrains`, SQL `models.Constraint`, `UserError` / `ValidationError`)
- **Web Controllers & Auth:** Odoo HTTP routing (`odoo.http.Controller`, `website`, `auth_signup`, session & CSRF protection, `BinaryBytes` image handling)
- **Templating & UI:**
  - **Website / Portal Frontend:** QWeb XML templates (`website.layout`), Bootstrap 5, Odoo `o_text_highlight` effects, custom CSS (`web.assets_frontend`), and Google Fonts (`Caveat`)
  - **Backend Admin UI:** Odoo declarative XML views (`<list>`, `<form>`, `<search>`, `<chatter/>`, `<menuitem>`, `ir.actions.act_window`)
- **Messaging & Tracking:** `mail.thread` integration with field change tracking (`tracking=True`) on price and listing state
- **Security:** Odoo 20 unified `ir.access.csv` combining CRUD permissions and row-level domain rules for Internal Users (`base.group_user`), Portal Students (`base.group_portal`), and Admins (`base.group_system`)

**Module Dependencies:** `base`, `mail`, `website`, `auth_signup`

---

## Key Features

### 1. Public Landing Page & Authentication
- **Custom Hero Landing Page (`/`):** Public welcome screen with handwritten-style typography (`Caveat`), marker/underline highlights, app preview card, and dynamic CTA buttons based on login state.
- **Student Registration & Login (`/web/signup`, `/web/login`):** Powered by Odoo's `auth_signup` module with custom Campus Marketplace login branding and password reset support.
- **Role-Based Post-Login Routing (`/campus/go`):**
  - **Portal Students (`base.group_portal`)** are directed to the student website marketplace (`/marketplace`).
  - **Internal Users / Staff (`base.group_user`)** are directed to the Odoo backend workspace (`/odoo`).

### 2. Student Website Marketplace (`/marketplace`)
- **Browse & Filter (`/marketplace`):** View all `available` listings in a card grid, switch to **My Listings** (`/marketplace?mine=1`), search by item title, and filter by category.
- **Post New Item (`/marketplace/new`):** Create listings with title, asking price, category, condition (`New`, `Like New`, `Used`), negotiable toggle, photo upload (resized up to `1024 × 1024`), and description.
- **Listing Detail & Offer Workflow (`/marketplace/<id>`):**
  - **Buyers** can view the current `best_offer`, submit new offers, and track their submitted offers.
  - **Sellers** can review incoming offers (sorted highest price first), **Accept** an offer (marking the listing `Sold` and recording buyer & selling price), **Refuse** (delete) offers, or **Cancel** an available listing.

```text
Available ──(seller accepts an offer)──▶ Sold
    │
    └──────(seller clicks Cancel)──────▶ Cancelled
```

### 3. Validation & Data Integrity
- **Database Constraints:** Asking prices and offer prices must be strictly positive (`CHECK(price > 0)`); category and tag names must be unique (`UNIQUE(name)`).
- **Business Constraints (`@api.constrains`):**
  - Sellers cannot place offers on their own listings.
  - Offers cannot be placed on `Sold` or `Cancelled` listings.
  - Non-negotiable listings reject offers lower than the asking price.

### 4. Multi-User Access Control (`ir.access.csv`)
- **Listings:** Authenticated users (`base.group_user` and `base.group_portal`) can read listings, while only the listing owner (`seller_id == user.id`) can edit or cancel/delete their own listing.
- **Offers:** Users can create and view offers, while only the listing's seller or the offer's buyer can update/delete an offer.
- **Categories & Tags:** Admins (`base.group_system`) manage categories and tags in **Campus Marketplace → Configuration**.

### 5. Odoo Backend Management (`/odoo`)
- Full backend **Campus Marketplace** app with list, form, search/group-by views (`Available` filter enabled by default), inline editable offers table, statusbar, and `<chatter/>` audit history for price and state changes.

---

## Project Structure

```text
campus_addons/
├── .gitignore
├── README.md
└── campus_market/
    ├── __init__.py                        # Imports models and controllers
    ├── __manifest__.py                    # Module metadata, dependencies, data & assets
    ├── controllers/
    │   ├── __init__.py
    │   └── main.py                        # Website routes (/, /campus/go, /marketplace/*)
    ├── models/
    │   ├── __init__.py
    │   ├── market_listing.py              # market.listing model + mail.thread + best_offer
    │   ├── market_offer.py                # market.offer model + constraints + accept/refuse
    │   ├── market_category.py             # market.category model
    │   └── market_tag.py                  # market.tag model
    ├── security/
    │   └── ir.access.csv                  # Odoo 20 CRUD + domain ownership rules
    ├── static/
    │   └── src/
    │       └── css/
    │           └── landing.css            # Landing page & marketplace styling
    └── views/
        ├── market_listing_views.xml       # Backend list, form, search & window action
        ├── market_category_views.xml      # Category views & action
        ├── market_tag_views.xml           # Inline-editable tag list & action
        ├── market_menus.xml               # Backend app menus
        └── website_templates.xml          # QWeb landing page, login branding & /marketplace UI
```

---

## Setup & Installation

1. **Prerequisites:**
   - **Odoo 20.0** (Community or Enterprise) and PostgreSQL
2. **Add to Odoo `addons_path`:**
   In your `odoo.conf`, include the path to this folder:
   ```ini
   addons_path = <path-to-odoo-addons>,C:\Users\HP\campus_addons
   ```
3. **Install the module:**
   ```bash
   ./odoo-bin -c <your.conf> -d <database> -i campus_market
   ```
4. **Enable Student Self-Signup (one-time in Odoo UI):**
   - Log in as Admin → open **Settings** → search **Customer Account** → select **Free sign up** → **Save**.
5. **Add Categories (Admin UI):**
   - Open **Campus Marketplace → Configuration → Categories** to add categories (e.g., `Books`, `Electronics`, `Cycles`).
6. **Upgrade after code changes:**
   - Restart the Odoo server (when changing Python files) and upgrade the module:
     ```bash
     ./odoo-bin -c <your.conf> -d <database> -u campus_market
     ```

---

## License

This module is licensed under **LGPL-3**.
