# Soul — Pharmacy ↔ Supplier (Django)

A web application implementing the flowchart: a landing page, sign-in / sign-up,
then a role-based branch on `is_pharmacy` into a **pharmacy dashboard** or a
**supplier dashboard** (selling page, analysis dashboard, search online, regular customers).

## Languages

Use the language selector in the header to switch between English and Arabic.
Arabic uses a right-to-left layout. Translation strings live in
`locale/ar/LC_MESSAGES/django.po`; after editing the catalog, run
`python manage.py compilemessages` (GNU gettext tools are required).

Project Proposal: Supplier-Offer Comparison and Ordering Platform for Egyptian Pharmacies
Prepared by: The East (Computer Science student team) | Date: November 2026 | Working title: Tawreed (توريد, 'supply')
How to read this document. Each statement is labeled: [V] verified from a cited public source (listed at the end), [A] assumption the team must validate through interviews, [R] team recommendation. Company figures are company-reported unless stated. Competitor features come from their own public descriptions; we have not tested them.
1. Executive Summary
Independent pharmacies in Egypt buy from many wholesalers and distributors, often by phone and WhatsApp. Our initial assumption is that this makes it slow to find an available item, compare offers, and keep an order record. Public sources partly support this [V], but they also show that several funded B2B pharmacy marketplaces already exist in Egypt [V]. A generic 'marketplace for pharmacies' is therefore not a realistic project for a student team.
We propose a deliberately narrower product: a lightweight, asset-light tool that lets a pharmacy compare current offers across the suppliers it already works with, and send structured orders to them. Suppliers keep their own prices, credit terms, and delivery. We do not handle payments, financing, or logistics in version 1. The goal is a 3-4 month MVP, tested with a small pilot of real pharmacies and suppliers before any expansion.
2. Problem Statement
Assumed problem
Evidence status
Pharmacists spend significant time on manual stock tracking and phone calls to distributors
Described in a LaunchAfrica profile of PharmacyMarts [V, company-sourced]. Time lost per day is unmeasured [A].
Delivery and payment terms vary by distributor, causing delayed stock and stock-outs
Same source [V, company-sourced].
Hard to know which supplier has an item right now
Plausible; supported by supply instability reported in Egypt during past shortages [V]. Needs interview confirmation [A].
Lack of price comparison
Needs refinement. Medicine prices in Egypt are set by the Egyptian Drug Authority (EDA) [V], so list prices for the same product do not differ. Real differences are likely in discounts, bonuses, payment terms, availability, and delivery [A].
No order history or shortage tracking
Plausible, especially for pharmacies without management software [A].
The specific problem we target: a pharmacist cannot quickly see, in one place, which of their suppliers can deliver an item today and on what effective terms.
3. Target Audience
Primary users
• Independent pharmacy owners and pharmacists. The market is mostly independents: the EDA reports 87,608 licensed pharmacies in Q3 2026 [V, secondary report], while the largest chain reports roughly 500 branches [V, LinkedIn market summary]. That is well under 1% of outlets by count (our calculation).
• Small and mid-size wholesalers and distributors who currently take orders by phone and WhatsApp [A].
Secondary users
• Pharmacy staff (assistants, purchasing clerks) who place the orders.
• Small pharmacy groups (2 to 5 branches).
• Later: manufacturers' sales teams, pharmacy chains, and delivery partners.
4. Proposed Solution
A mobile-first web app (Arabic and English) with two sides:
• Pharmacy side: search a medicine, see every linked supplier's current offer (stock status, discount or bonus, minimum order, delivery note, last update), and send an order split by supplier.
• Supplier side: upload a daily price and stock list (Excel/CSV template) and receive structured orders to confirm, partly confirm, or reject.
Key design choice [R]: bring your own suppliers. A pharmacy first links the suppliers it already trusts and buys from, rather than being moved to a platform-chosen vendor. This respects existing credit relationships, avoids us becoming a licensed distributor, and gives the supplier a reason to participate (it keeps its customer).
5. Core Features (MVP)
1.  Accounts and verification: phone-number login; manual verification of pharmacy and supplier licenses by the team.
2.  Supplier offer upload: Excel/CSV template with product, price, discount/bonus, stock status; timestamp on every offer.
3.  Medicine search: Arabic and English, brand and active ingredient, tolerant of spelling variants.
4.  Offer comparison: one product, all linked suppliers, ranked by effective net cost and availability.
5.  Cart and structured order: orders split per supplier; sent in-app and via a WhatsApp share link or PDF so suppliers who stay on WhatsApp still receive them.
6.  Supplier response: confirm, partial confirm, or reject with a reason.
7.  'Can't find it' request: a pharmacist posts a needed item; linked suppliers can reply.
8.  Order history and reorder of frequent items.
Explicitly out of scope for v1: payments, financing or BNPL, delivery logistics, inventory/POS integration, AI forecasting, controlled or narcotic substances.
6. User Journey: Typical Purchasing Scenario
1.  A pharmacist notices that a chronic-use medicine is nearly out of stock and opens the app.
2.  She searches the product name (Arabic or English) and picks the right pack.
3.  The app lists her three linked suppliers: one shows 'in stock, 12% discount', one 'in stock, bonus pack', one 'unavailable' (offers updated this morning).
4.  She adds the item, plus two others, to her cart; the app splits the order by supplier and shows the net total for each.
5.  She submits; each supplier receives a structured order (in-app, plus a WhatsApp message with the same content).
6.  One supplier confirms fully, one confirms two of three items. She is notified.
7.  The unavailable item is posted as a 'can't find it' request; a fourth supplier replies the same afternoon.
8.  The order is saved to history for easy reordering next week.
Illustrative scenario; the real flow will be refined in pharmacist interviews.
7. Market Analysis
Market context [V]
• Drug prices and distributor/pharmacy margins are regulated by the EDA. Under the framework reported in September 2026, margins on locally made essential medicines are 8% (distributor) and 22% (pharmacy) for packs under EGP 500, and 5.8% and 20% above that.
• Local manufacturing covers 92-94% of demand for essential and chronic medicines (EDA chairman, August 2026).
• A national Track & Trace system launched in February 2026 and will be rolled out over three to five years.
• A Federation of Egyptian Chambers of Commerce pharma-division head projects Egyptian drug sales above EGP 330 billion by end of 2026, versus EGP 290 billion in 2025 (a projection, not an audited figure).
• A Federation official has claimed about 1,500 pharmacies closed due to margin pressure (stakeholder claim, unverified).
Existing alternatives and competitors [V, from public descriptions; current status in 2026 not independently checked]
Player
What public sources say
Grinta
Managed B2B marketplace for independent pharmacies: multiple vendors, fulfillment, demand planning, inventory financing. Raised US$8M seed (2022) and another round in 2025; acquired Auto-Cure (2023). Reported 14,000 registered pharmacies by late 2022 (company claim).
Chefaa Makhazen / Chefaa Supply
B2B supply app from Egypt's large digital pharmacy brand: verified suppliers, live stock, transparent pricing, deferred payment, consolidated delivery.
PharmacyMarts
Managed B2B marketplace: compares supplier offers, flexible payment plans, consolidated delivery within 24 hours; also ERP and stock financing.
i'SUPPLY
Founded 2021; multi-seller marketplace linking manufacturers, distributors, wholesalers, and pharmacies, with financing.
Aumet (Platform One)
Regional B2B platform that acquired Egypt's Platform One in 2021.
Others
Pharmacy management software (e.g., PharmaSyst) and distributor ordering apps (e.g., Ibn Sina Pharma).
Phone and WhatsApp
The incumbent default.
Market gaps (hypotheses to test) [A]
• Most incumbents are managed marketplaces that consolidate orders and often bundle financing. A pharmacist who prefers to keep buying from long-standing suppliers on existing credit terms may not be served well.
• Small local wholesalers may not want to be absorbed into someone else's fulfillment network but still need digital order intake.
• Honest caveat: incumbents could add a 'my suppliers' mode quickly. Our advantage would be speed of pilot learning and focus, not technology.
8. Unique Value Proposition
• For pharmacies: see all your own suppliers' current offers in one screen, and send orders in seconds, without changing who you buy from.
• For suppliers: digital order intake and offer publishing at no switching cost, keeping your customers, prices, and credit terms.
• For both: no financing, no forced consolidation, works alongside WhatsApp rather than replacing it overnight.
The differentiator is the model (supplier-owned relationships, asset-light), not a unique technology.
9. Technical Feasibility
Recommended stack [R] (chosen for team familiarity, low cost, and low-end Android/low-bandwidth use):
Layer
Choice
Client
Responsive Progressive Web App (React or Vue), Arabic RTL first
Backend
Python (FastAPI) REST API
Database
PostgreSQL with trigram/full-text search for fuzzy Arabic and English matching
File import
Server-side Excel/CSV parsing with validation and error reports for suppliers
Auth
Phone-number OTP plus role-based access (pharmacy, supplier, admin)
Notifications
In-app, plus WhatsApp share links in v1 (avoids paid WhatsApp Business API costs initially)
Hosting
A single managed cloud instance with automated backups
Hardest technical problem: matching the same product across suppliers' inconsistent names. Approach: a master product catalog, fuzzy matching with admin review, and supplier-side mapping that is remembered. Availability of an official or licensed product data source must be confirmed [A].
Feasibility judgment: the MVP is achievable for 3-5 students in 3-4 months because it excludes payments, logistics, and integrations.
10. Business Model
Revenue is not the first priority; adoption is. Options in order of realism [R]:
1.  Free for pharmacies and for suppliers during the pilot.
2.  Supplier subscription: premium listing, order analytics, multi-user accounts.
3.  Pharmacy premium: price/availability alerts, purchase analytics.
4.  Transaction fee only if the platform handles orders end to end. Caution: because margins are regulated, any fee structure needs legal review so that it does not conflict with EDA pricing rules.
5.  Partnerships with licensed financiers or delivery providers rather than building those ourselves.
No revenue forecast is offered: price sensitivity and willingness to pay are unknown [A].
11. Challenges and Risks
Area
Risk
Mitigation
Technical
Product-name matching errors could cause wrong-item orders
Mandatory pack confirmation screen; admin review; start with a limited catalog
Technical
Stale supplier data
Show 'last updated' on every offer; hide offers older than a set limit
Operational
Two-sided cold start: pharmacies need suppliers and vice versa
Start from suppliers' existing customers: onboard 3-5 suppliers and their own pharmacies
Operational
Suppliers may resist transparent comparison
Comparison only among suppliers the pharmacy itself linked; suppliers control what they publish
Legal/regulatory
Whether facilitating orders implicates distribution licensing; EDA pricing rules; Track & Trace obligations
Take legal advice before launch; position v1 as an information and order-messaging tool, not a seller [A]
Legal
Personal and business data (Personal Data Protection Law No. 151 of 2020 [team knowledge; verify with counsel])
Minimal data, consent, secure storage
Market
Funded incumbents with financing offers
Narrow focus; validate demand before scaling
Adoption
Habit of WhatsApp and phone; trust in a student team
Free pilot, in-person onboarding, Arabic-first design
Team
Student time constraints
Strict MVP scope; one clear owner per module
12. Future Development
• Inventory or POS import for low-stock alerts and auto-suggested reorders.
• Integration with the national Track & Trace system, if access becomes available.
• Supplier analytics (demand by area and product).
• Partnerships for financing and delivery.
• Public 'open marketplace' mode once a critical mass of suppliers exists.
• Better product matching (ML-assisted) and demand forecasting.
• Expansion to other governorates, then other markets.
13. Critical Evaluation and Validation Plan
Is the problem genuine? Probably yes, but not unique: the number of funded competitors is itself evidence that pharmacies and suppliers need better ordering tools. The problem is real; the opportunity for a generic marketplace is not open to us. The 'price comparison' framing was weak because prices are regulated; we reframed it as effective offer comparison.
Technically feasible? Yes, within the narrowed scope.
Commercially feasible? Uncertain. Willingness to pay and the pharmacy/supplier appetite for a non-managed model are unproven. We therefore recommend validating before building at scale:
1.  Interview 15-20 pharmacists (Greater Cairo plus at least two other governorates) and 5-10 small wholesalers about their current ordering process, time spent, and why they do or do not use existing platforms.
2.  Build a clickable prototype and test it with the same people.
3.  Run a 6-8 week pilot with about 10 pharmacies and 3 suppliers. Track weekly active pharmacies, share of orders sent through the app, supplier response time, and self-reported time saved.
4.  Decide to continue, pivot, or stop based on that evidence.
Sources
• Wamda, 'The issue of e-pharmacy in Egypt' (Jan 2022): wamda.com/en/2022/01/issue-e-pharmacy-egypt
• Chefaa, About us: chefaa.com/en/about-us
• LaunchAfrica, PharmacyMarts profile: launchafrica.vc/pharmacymarts
• Zawya, 'Pharmacy Marts raises funding round'; HackerNoon, 'Meet Pharmacy Marts' (2024)
• Wamda, 'Grinta raises $8 million seed round' (Nov 2022); 'Grinta acquires Auto-Cure' (Aug 2023)
• Daba Finance, 'Grinta expands with new funding and Citi Clinic acquisition' (Mar 2025)
• Egypt Innovate, 'Aumet acquires Platform One'; Preqin and Liners profiles of i'SUPPLY
• Enterprise, 'The EDA rewrites its drug pricing rulebook' (27 Sep 2026)
• Business Monthly, EDA chairman interview (5 Aug 2026)
• Al Arabiya, drug market projections (18 Mar 2026)
• Arab News, rising medicine costs and pharmacy closures claim
• Mada Masr, reports on drug pricing and shortages (2020, 2023)
• EDA Q3 2026 licensing highlights, as reproduced on LinkedIn (secondary source)




## Flow (from the diagram)

```
start → land page → sign_in or sign_up?
                       ├─ sign_up → create account (choose Pharmacy or Supplier)
                       └─ sign_in → is_pharmacy?
                                      ├─ yes → pharmacy dashboard
                                      └─ no  → supplier dashboard
```

Signed-in users visiting `/` are sent straight to their dashboard.
Role guards (`accounts/decorators.py`) keep each side off the other's pages.

## Features

**Accounts (`accounts`)**
- Custom user model with the `is_pharmacy` flag from the diagram, plus business name, phone, city, address.
- Sign up (pick your role), sign in (routes by `is_pharmacy`), sign out.

**Pharmacy (`/pharmacy/`)**
- Dashboard: stock count, pending orders, total spent, low-stock alerts, recent orders.
- **Search online**: search all suppliers' medicines by name/generic/supplier, filter by category, supplier, in-stock.
- Cart (session-based) → checkout creates **one order per supplier**, with stock validation.
- Orders: track status, cancel pending/confirmed orders, confirm delivery (adds stock to inventory).
- Inventory: on-hand quantities, reorder levels, low-stock warnings, manual adjustments.

**Supplier (`/supplier/`)**
- Dashboard: revenue, pending orders, customers, low-stock products, recent orders.
- **Selling page** (`/supplier/products/`): create/edit/delete products you sell.
- Orders: confirm → ship → delivered (invalid jumps are rejected).
- **Analysis dashboard** (`/supplier/analytics/`): revenue last 6 months (chart), units sold, top products, orders by status, top customers.
- **Regular customers** (`/supplier/customers/`): pharmacies ranked by orders/spend (Regular = 2+ completed orders).
- **Search online** (`/supplier/search/`): find pharmacies by name/city — including ones that aren't customers yet.

## Run it

Requires Python 3.15. Dependencies are declared in `pyproject.toml`
(Django `>=6.1,<7.0`) and exactly pinned by `uv` in `uv.lock`.

```bash
uv sync                        # create .venv and install Django
uv run python manage.py migrate
uv run python manage.py seed_demo   # demo accounts + products + orders (idempotent)
uv run python manage.py runserver
```

Then open <http://127.0.0.1:8000/>.

## Public presentation with Cloudflare Quick Tunnel

The default `development` mode only allows local hosts and does not trust
forwarded headers. To publish a presentation, install `uv` and
[`cloudflared`](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/downloads/),
then run this single command:

```bash
bash scripts/publish-cloudflare-quick-tunnel.sh
```

The script selects `cloudflare_quick_tunnel` mode, creates a stable private
secret key outside the repository on first run (or uses `DJANGO_SECRET_KEY` if
you provide one), applies migrations, collects static files, starts Gunicorn
on loopback, and launches `cloudflared`. Open the generated
`https://<generated-name>.trycloudflare.com` URL printed by `cloudflared`.
Each new Quick Tunnel URL is accepted automatically. Press Ctrl+C to stop the
server and tunnel. The mode trusts Cloudflare's overwritten
`X-Forwarded-Proto` value for HTTPS detection, sends secure cookies and a
one-year HSTS policy, and never exposes the Django origin beyond loopback.

Optional environment variables:

| Variable | Purpose |
| --- | --- |
| `DJANGO_DEPLOYMENT_MODE` | `development` (default), `cloudflare_quick_tunnel`, or `production`. |
| `DJANGO_SECRET_KEY` | Required outside development; generate a private key and keep it out of source control. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames. Quick Tunnel mode adds `.trycloudflare.com`; production requires this variable. Do not use `*`. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Optional comma-separated, scheme-qualified origins (for example `https://app.example.com`). Quick Tunnel mode adds `https://*.trycloudflare.com`. |
| `DJANGO_TRUST_X_FORWARDED_PROTO` | Whether Django trusts `X-Forwarded-Proto`. Defaults on only for Quick Tunnel mode; only enable when the proxy overwrites/sanitizes the header and the origin is not directly reachable by untrusted clients. |
| `DJANGO_DEBUG` | Development only; non-development modes reject `True`. |

Quick Tunnel is intended for temporary presentations, not as a production
hosting service. It has no stable hostname or availability guarantee, and the
wildcard necessarily trusts origins from every `trycloudflare.com` subdomain.
CSRF tokens and host validation remain enabled, but the wider origin trust
surface is a limitation; do not use this mode for sensitive accounts or
long-term hosting. This project has no media uploads; deploy collected static
files using a production web server/CDN. It currently uses SQLite, which is
appropriate only for a small single-instance presentation.

The publishing script disables seeded demo accounts before starting the
public server, including accounts left in an existing local database. The
`seed_demo` command only works in local development and generates new random
passwords, shown only in that command's terminal output. Django settings,
Python files, and templates are server-side and are not served as web pages;
HTML, JavaScript, and CSS sent to browsers are public by design and must never
contain secrets.

`check --deploy` may report that `SECURE_HSTS_INCLUDE_SUBDOMAINS` and
`SECURE_HSTS_PRELOAD` are disabled. They are intentionally opt-in: enable
subdomain HSTS only when every subdomain is HTTPS-only, and enable preload
only after reviewing the browser preload-list requirements and impact. These
are the remaining warnings in Quick Tunnel and production modes. Running
`check --deploy` in default development mode also reports W004, W008, W009,
W012, W016, and W018 because development deliberately uses no HSTS or HTTPS
redirect, a development-only secret key, insecure cookies, and `DEBUG=True`;
do not expose that mode publicly.

### Moving to a stable custom domain

Use `DJANGO_DEPLOYMENT_MODE=production`, set a private `DJANGO_SECRET_KEY`,
and set `DJANGO_ALLOWED_HOSTS` to exact domain names (for example
`app.example.com,www.example.com`). Set
`DJANGO_CSRF_TRUSTED_ORIGINS=https://app.example.com` when the trusted origin
differs from the request host. Production requires HTTPS and enables one-year
HSTS; verify HTTPS and all needed subdomains before deploying because browsers
cache HSTS. If TLS terminates at a reverse proxy, set
`DJANGO_TRUST_X_FORWARDED_PROTO=true` only when that proxy replaces incoming
forwarded-protocol headers and the Django origin is network-restricted.

### Local demo data

Run `uv run python manage.py seed_demo` only in development to create sample
accounts and data. It generates fresh random passwords and prints them only
to the local terminal. For a public server, use the publishing script; it
deactivates seeded accounts before launch.

## Tests

```bash
uv run python manage.py test
```

Tests cover the auth flow (`is_pharmacy` routing, role guards), the supplier
selling page, pharmacy search filters, cart/checkout (one order per supplier,
stock validation), the order lifecycle (supplier status flow, pharmacy receipt
→ inventory, cancellation rules, ownership), and the supplier
analytics/customers/search pages.

## Project layout

```
config/            project config: settings, root urls, wsgi/asgi
apps/              local Django apps (packages: apps.accounts, apps.orders, ...)
  accounts/        custom User (is_pharmacy), signup/signin views, role decorators
  core/            landing page + seed_demo management command
  catalog/         Product, pharmacy InventoryItem, supplier selling-page views
  orders/          Order/OrderItem, session cart, pharmacy + supplier views/urls
templates/         base, landing, accounts, pharmacy/*, supplier/*
static/            css/style.css (light trust theme), js/main.js, imag/ (landing photos + logo.jpg brand mark)
manage.py          Django entry point
pyproject.toml     dependencies (uv; package = false — app, not a library)
db.sqlite3         local dev database (created by migrate; gitignored)
```

App labels (`accounts`, `catalog`, `core`, `orders`) are unchanged by the
`apps/` grouping, so existing migrations, `AUTH_USER_MODEL = "accounts.User"`,
and URL namespaces (`accounts:login`, …) keep working as-is.

Notes:
- Revenue in analytics counts orders that are Confirmed, Shipped or Delivered (not Pending/Cancelled).
- Supplier stock is validated at checkout; it is not reserved/deducted automatically.
- Local development uses a non-production development key and `DEBUG=True`; non-development modes require environment configuration.
