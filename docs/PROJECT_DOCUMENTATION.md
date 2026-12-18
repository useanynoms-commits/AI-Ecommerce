# Project Documentation

## Introduction

E-Commerce is a web shop with a public product catalog, customer accounts, shopping cart and wishlist, checkout, order management, admin tools, and optional AI shopping assistance. The browser interface is rendered with React Router's server rendering and gets commerce data from a FastAPI service.

**Why this section matters:** It tells a new contributor what the application does and which two running processes form its core.

## Background study

Online stores coordinate several kinds of state: catalog data, anonymous or signed-in shopping activity, payment/checkout state, customer identity, and fulfillment. This project separates the browser interface from API/business logic. SQLAlchemy persists durable commerce records; Redis can hold short-lived anonymous cart/wishlist state; the frontend calls API routes through one Axios client. Optional retrieval and language-model features use separate AI modules so ordinary catalog and checkout flows do not depend on an LLM.

**Where it is reflected:** `frontend/`, `app/routers/`, `app/models/`, `app/anonymous_store.py`, and `app/ai/`.

## Theory and concepts

- **Client/server architecture:** the browser requests JSON from FastAPI; API handlers validate input, apply access rules, and read/write database models.
- **SSR:** React Router loaders fetch initial public page data on the server. Root/site route files create the rendered document and page metadata.
- **Relational persistence:** SQLAlchemy maps Python models to tables and relationships. FastAPI dependencies create and close request-scoped sessions.
- **JWT authentication:** login issues signed tokens; request dependencies validate tokens and enforce roles.
- **Anonymous shopping:** a session header identifies a visitor; Redis stores guest cart/wishlist when configured. On login, the auth flow can associate guest data with the user.
- **Retrieval and recommendation:** product text is embedded locally and indexed in FAISS; AI routes use retrieval context for semantic search, recommendations, related products, or chatbot tools. Gemini generates language responses.

**Why these choices:** Each mechanism addresses a specific need: rendering and SEO, persistent commerce data, protected actions, shopping before login, or product discovery.

## Methodology and workflows

### Startup

`app/main.py` constructs the FastAPI application, CORS, database tables, static upload mount, and API routers. `frontend/app/routes.js` defines the React Router tree. `frontend/app/root.jsx` loads global theme/brand data, provides the shared shell, and renders the nested route outlet. Development commands are in `frontend/package.json`; Vite config chooses port 5174.

### Catalog browse and product detail

1. `frontend/app/routes/site.jsx` loader fetches initial products, categories, featured items, and homepage coupons for `/`.
2. `frontend/src/lib/ssr-data.jsx` exposes loader data to the page.
3. `frontend/src/pages/Home.jsx` renders `CouponStrip`, `FeaturedCarousel`, product rows, categories, and catalog cards.
4. Shared product components call API routes for later interactions.
5. `app/routers/product.py` and `categories.py` validate requests and query SQLAlchemy models; response shapes come from `app/schemas/schemas.py`.

### Login and authorization

1. Login/register pages call the shared Axios client in `frontend/src/api/client.js`.
2. `app/routers/auth.py` verifies credentials, hashes/stores passwords through `app/utils.py`, and issues JWTs via `app/routers/Oauth2.py`.
3. The frontend Zustand auth store keeps session state; the Axios interceptor attaches access tokens and attempts refresh after a 401.
4. `ProtectedRoute.jsx` waits for persisted auth hydration, then applies login and role redirects. Backend route dependencies remain the security boundary; frontend guards are UX only.

### Cart, wishlist, checkout, and orders

1. `frontend/src/store/cart.js`, product cards/details, and cart/wishlist pages call `/api/cart` or `/api/wishlist`.
2. `app/routers/addToCart.py` and `wishlists.py` select guest or authenticated behavior. `app/anonymous_store.py` accesses Redis or its in-process fallback for guests.
3. Checkout pages gather address and payment details; `app/routers/checkout.py` validates stock, coupon, and payment inputs and creates checkout/order records according to the configured integration.
4. `app/routers/order.py` serves customer orders and controlled fulfillment updates. Admin order screens invoke those protected routes.

### Coupons, appearance, and brand

- `app/routers/coupons.py` contains admin CRUD, public active-coupon listing, and coupon validation. Homepage coupons are loaded by the SSR site loader and rendered by `frontend/src/components/CouponStrip.jsx`; checkout applies the code.
- `app/routers/theme.py` persists color tokens in `StoreSetting`. `frontend/src/pages/admin/AdminCustomization.jsx` edits HSL sliders and previews CSS variables applied by `frontend/src/lib/store-theme.js`.
- `app/routers/brand.py` persists the name/logo data in `StoreSetting`, validates image format/size and restricts active SVG content. `AdminBrand.jsx` uploads and previews files; `BrandContext.jsx`, `Navbar.jsx`, `AuthShell.jsx`, and `SiteFooter.jsx` show the current brand.

### Admin operations

`app/scripts/create_admin.py` creates or promotes a user and sets its password. Admin pages are routed in `frontend/app/routes.js`, nested in `AdminLayout.jsx`, and implemented under `frontend/src/pages/admin/`. Backend authorization is enforced by `require_roles` in `app/routers/Oauth2.py`.

### AI requests

`frontend/src/components/ChatWidget.jsx` and search/recommendation/product pages call the AI API routes. `app/routers/ai.py` is the HTTP boundary. It delegates to `app/ai/agent.py`, `llm.py`, `rag.py`, and `embeddings.py`. The agent selects tools, retrieval provides catalog context, Gemini generates language, and FAISS/embeddings support local semantic retrieval. Admins configure the Gemini model and encrypted API key from Admin Studio → AI engine. AI is optional and should not be assumed in the base storefront workflow.

## Materials and technologies used

| Layer | Tools |
|---|---|
| Frontend runtime | React 18, React Router 7 framework mode/SSR, Vite 5 |
| UI | Tailwind CSS 3, project CSS, Lucide React icons, `@dazecoop/liquid-glass` |
| Browser data/state | Axios, Zustand, React Hot Toast |
| API/backend | Python, FastAPI, Uvicorn, Pydantic |
| ORM/database | SQLAlchemy, SQLite by default; SQLAlchemy database URL allows compatible servers |
| Identity | JWT (`python-jose`), bcrypt/passlib |
| Anonymous persistence/background jobs | Redis client, Celery (optional Redis services) |
| AI | Google Gemini API, Sentence Transformers, MiniLM embeddings, FAISS, NumPy |
| Payments | Integration code in `app/routers/checkout.py`; configure credentials/provider and validate deployment settings before use |

Dependency declarations: root `requirements.txt`; frontend `frontend/package.json` and lockfile.

## Results

The codebase provides an SSR storefront, API-driven catalog and shopping flows, role-protected administration, database-backed appearance/brand settings, public coupon display, and optional AI endpoints. The standard local configuration uses SQLite and can run without Redis or Gemini, subject to the features that require those services.

**Evidence locations:** API routes in `app/routers/`; page routes in `frontend/app/routes.js`; environment and scripts in the root README.

## Analysis and discussion

The layered structure makes a feature traceable from a React page through Axios to an API router, schema, and model. Keep request and response contracts aligned across those layers. SSR data and client-side requests can both be involved on a screen, so inspect both before changing loading behavior. Redis fallback is process-local; it is convenient in development but is not durable or shared across workers. Table creation currently uses `Base.metadata.create_all`; there is no formal Alembic migration history. Payment and AI integrations require environment-specific configuration and must be verified on the actual deployment.

## Justification summary

| Design decision | Brief reason |
|---|---|
| Separate React SSR frontend and FastAPI API | UI routing/rendering and business/data rules can evolve independently. |
| SQLAlchemy models and schemas | Models define persistence; schemas define validated API shapes. |
| JWT and role dependencies | Protected operations have a consistent server-side authorization check. |
| Redis-backed guest cart/wishlist with fallback | Guests can shop before account creation; local fallback lowers setup requirements. |
| Server-rendered route loaders and metadata | Initial content is available to crawlers and reduces client-only blank loading. |
| Optional AI modules | AI discovery features can be disabled without making them a dependency of every commerce route. |
| Admin-managed theme and brand | Store presentation can be changed through the UI instead of editing source tokens for each change. |

## Conclusions

The project is a modular e-commerce application whose main path is browser route → API client → FastAPI router → SQLAlchemy session/model. For future work, preserve that traceability, document environment changes, protect secrets, and validate server-side authorization independently of UI behavior.

## Future scope

- Add Alembic migrations and automated backup/restore guidance.
- Add deployment manifests or Docker Compose for repeatable services.
- Add integration/contract tests for auth, anonymous cart merge, coupons, checkout, and role restrictions.
- Add observability and production health checks for Redis, payment callbacks, and AI providers.
- Add object storage/CDN for uploaded assets and stronger production media policies.
- Add admin audit logs and coupon performance reporting.
- Validate accessibility, SEO metadata, and responsive behavior on representative production data.

## File map and effects

| File/folder | What it does / where changes take effect |
|---|---|
| `app/main.py` | API construction, CORS, table initialization, uploads mount, router registration; affects every API request and service startup. |
| `app/database.py` | Reads `DATABASE_URL`, builds engine/session, supplies request-scoped DB sessions. |
| `app/models/models.py` | SQLAlchemy entities and relationships; affects persisted schema and queries. |
| `app/schemas/schemas.py` | Pydantic validation/response contracts; affects accepted API payloads and serialized output. |
| `app/routers/auth.py` | Register/login/refresh/logout; affects customer and admin sign-in. |
| `app/routers/Oauth2.py` | Token decode and role dependencies; affects protected API access. |
| `app/routers/users.py` | Profile/user operations and registration support. |
| `app/routers/product.py` | Product list/detail/admin writes and image endpoints; affects catalog and admin products. |
| `app/routers/categories.py` | Category reads/writes; affects category browsing and admin categories. |
| `app/routers/addToCart.py` | Cart HTTP routes; affects guest and account shopping bags. |
| `app/routers/wishlists.py` | Wishlist routes; affects saved products. |
| `app/routers/checkout.py` | Checkout/payment and order creation path; affects final purchase. |
| `app/routers/order.py` | Customer order reads and fulfillment/admin updates. |
| `app/routers/coupons.py` | Coupon CRUD, availability, validation; affects studio offers and checkout discounts. |
| `app/routers/theme.py` | Store color API; affects admin appearance and CSS variables. |
| `app/routers/brand.py` | Store name/logo API and logo validation; affects site-wide identity. |
| `app/routers/admin.py` | Analytics and admin-specific data operations. |
| `app/routers/search.py` | Product search and related query history. |
| `app/routers/ratings.py`, `comment.py` | Product ratings/reviews; affect product detail feedback. |
| `app/routers/ai.py` | HTTP API for AI features; connects frontend to AI modules. |
| `app/anonymous_store.py` | Redis guest cart/wishlist storage and memory fallback. |
| `app/ai/llm.py` | Gemini API client and response wrapper. |
| `app/ai/embeddings.py` | Product embedding generation/index lifecycle. |
| `app/ai/rag.py` | Retrieval context for semantic/product queries. |
| `app/ai/agent.py` | Support agent prompt, tools, and orchestration. |
| `app/celery_app.py`, `app/tasks.py` | Background task app and task definitions (Redis-backed when enabled). |
| `app/utils.py` | Shared password/image/helper logic. |
| `app/scripts/create_admin.py` | Admin bootstrap; creates or promotes an account and sets its password. |
| `scripts/seed_database.py` | Optional sample catalog import from `seed-products.csv`. |
| `frontend/app/routes.js` | Route tree; affects page URLs and nesting. |
| `frontend/app/root.jsx` | Global SSR shell, theme/brand loader, Navbar/footer/chat. |
| `frontend/app/routes/site.jsx` | Public page loaders, SEO metadata, SSR data. |
| `frontend/app/routes/*.jsx` | Thin route adapters to UI pages. |
| `frontend/src/api/client.js` | API base URL, auth refresh interceptor, anonymous session header. |
| `frontend/src/store/auth.js` | Client auth persistence and role helpers. |
| `frontend/src/store/cart.js` | Cart client state and API synchronization. |
| `frontend/src/lib/ssr-data.jsx` | Makes route loader data available to page components. |
| `frontend/src/lib/store-theme.js` | Theme defaults, CSS variable application, SSR variable mapping. |
| `frontend/src/context/BrandContext.jsx` | Shared brand identity state across React components. |
| `frontend/src/components/` | Navbar, coupon strip, product cards/rows, chat widget, footer, shared elements. |
| `frontend/src/pages/` | Customer storefront, account, cart, checkout, order and wishlist screens. |
| `frontend/src/pages/admin/` | Admin dashboard, catalog, orders, coupons, appearance and brand screens. |
| `frontend/src/index.css` | Shared tokens, responsive styles, storefront/admin component styling. |
| `frontend/tailwind.config.js` | Tailwind theme and utility configuration. |
| `frontend/package.json` | Frontend dependencies and dev/build/start scripts. |
