# Codebase memory: E-Commerce

This is the maintained orientation and change-impact map for this repository. Validate details against source when they may have changed. Project documentation: [docs/PROJECT_DOCUMENTATION.md](docs/PROJECT_DOCUMENTATION.md). Setup, deployment, admin operations, and database inspection: [README.md](README.md).

## System overview

```text
Browser / crawler
  -> React Router 7 SSR route + loader (frontend/app)
  -> React page/component (frontend/src)
  -> Axios client (frontend/src/api/client.js)
     -> FastAPI route (app/routers)
        -> Pydantic schema (app/schemas/schemas.py)
        -> role/auth dependency (app/routers/Oauth2.py)
        -> SQLAlchemy session (app/database.py)
           -> SQLAlchemy model (app/models/models.py) -> SQLite by default
        -> Redis guest store (app/anonymous_store.py) when configured
        -> AI modules for optional retrieval/chat tasks (app/ai)
```

The API is normally `http://localhost:8000`; the Vite development SSR app is `http://localhost:5174`. Production frontend scripts are React Router build/start. Root `requirements.txt` and `frontend/package.json` are the dependency sources.

## Actual technology by layer

- UI: React 18, React Router 7 framework mode / SSR, Vite 5, Tailwind CSS 3, custom CSS, Lucide React, `@dazecoop/liquid-glass`.
- Client state/network: Zustand 4, Axios, React Hot Toast.
- API: Python, FastAPI, Uvicorn, Pydantic, SQLAlchemy.
- Persistence: SQLite by default, via SQLAlchemy; `DATABASE_URL` can select a compatible DB. Tables are initialized using `Base.metadata.create_all`; no Alembic migration set is present.
- Security: JWT via python-jose, bcrypt/passlib password hashing, backend role dependencies.
- Guest state / tasks: Redis client and Celery are optional; anonymous store has a process-local fallback.
- AI: Google Gemini API (optional hosted LLM), Sentence Transformers MiniLM embeddings, FAISS, NumPy.
- Uploads: local `uploads/` served by FastAPI at `/uploads`.
- Payment flow: implementation in `app/routers/checkout.py`; confirm actual credentials/provider callback settings in that module and deployment environment before production use.

## Repository map and effect of changes

### Backend

- `app/main.py`: constructs FastAPI, configures CORS, initializes tables, mounts uploads, registers every router. Changes affect API startup and route availability.
- `app/database.py`: loads dotenv, requires `DATABASE_URL`, creates SQLAlchemy engine/session and `get_db`. Changes affect every DB-backed route.
- `app/models/models.py`: tables/relationships (`User`, `Product`, `Category`, `Order`, `Cart`, `Wishlist`, `Coupon`, reviews, analytics, `StoreSetting`, chat). Model edits affect DB schema and ORM queries.
- `app/schemas/schemas.py`: Pydantic input/output types; contract edits must match frontend/API use.
- `app/utils.py`: shared password and upload/helper behavior.
- `app/routers/Oauth2.py`: token validation and `require_roles`; backend authorization boundary.
- `app/routers/auth.py`: registration, login, refresh/logout; interacts with user model and token helpers.
- `app/routers/users.py`: user/profile endpoints and role-limited operations.
- `app/routers/product.py`: catalog list/detail, admin product writes, image endpoints, AI reindex hooks.
- `app/routers/categories.py`: category listing/admin edits.
- `app/routers/addToCart.py`: cart endpoints select guest session vs authenticated user behavior.
- `app/routers/wishlists.py`: guest/authenticated saved-product operations.
- `app/anonymous_store.py`: Redis guest cart/wishlist/session access, TTL and memory fallback.
- `app/routers/checkout.py`: checkout/payment preparation, coupon/stock checks, order writes, related purchase flow.
- `app/routers/order.py`: order creation/list/detail and fulfillment status/tracking updates.
- `app/routers/coupons.py`: admin CRUD, currently valid public coupon list, apply/validation, discount calculation.
- `app/routers/theme.py`: stores per-section theme colors in `StoreSetting`; consumed by SSR shell and appearance editor.
- `app/routers/brand.py`: stores brand name and validated PNG/JPG/SVG data URL in `StoreSetting`; logo content/size checks are server-side.
- `app/routers/admin.py`: analytics and admin-specific functions/imports.
- `app/routers/search.py`: product search and search-history behavior.
- `app/routers/ratings.py`, `app/routers/comment.py`: ratings and product comments/reviews.
- `app/routers/ai.py`: HTTP boundary for chatbot, semantic search, recommendations, related items, description generation and index operations.
- `app/ai/llm.py`: Gemini API client and response normalization. Requires a Gemini key for hosted-language calls.
- `app/ai/embeddings.py`: product text embedding and FAISS index lifecycle.
- `app/ai/rag.py`: retrieval and product context formatting.
- `app/ai/agent.py`: support-agent tool orchestration and response context.
- `app/celery_app.py`, `app/tasks.py`: optional background worker and email/task functions.
- `app/scripts/create_admin.py`: invoked as `python -m app.scripts.create_admin EMAIL PASSWORD` from repo root. Creates admin or promotes an existing account and resets its password.
- `scripts/seed_database.py`, `seed-products.csv`: optional catalog seed. Inspect `--wipe` behavior first; it deletes catalog data.

### Frontend framework and shell

- `frontend/vite.config.js`: Vite React Router plugin and development port 5174.
- `frontend/package.json`: `npm run dev`, `npm run build`, `npm run start`.
- `frontend/app/routes.js`: complete framework route tree; add routes here and route adapter files as needed.
- `frontend/app/root.jsx`: root loader fetches theme/brand for SSR, document shell, theme variables, BrandProvider, Navbar, page outlet, footer, chat, toast.
- `frontend/app/routes/site.jsx`: public page loaders, homepage initial products/categories/featured/active coupons, product/search data, route metadata/canonical/robots rules, SSR data provider.
- `frontend/app/routes/*.jsx`: route adapters that connect framework loaders to pages. `admin-layout.jsx` nests admin pages.
- `frontend/app/routes/sitemap.jsx`, `robots.jsx`: crawler resources.

### Frontend shared code and pages

- `frontend/src/api/client.js`: Axios base URL (`VITE_API_URL`, fallback localhost:8000), access token attachment/refresh, anonymous `X-Session-Id`. Most API calls use this client.
- `frontend/src/store/auth.js`: Zustand authentication state/persistence and role helpers.
- `frontend/src/store/cart.js`: Zustand bag state and API synchronization.
- `frontend/src/components/ProtectedRoute.jsx`: waits for persisted auth hydration then checks login/role for private/admin screens. UI guard complements but never replaces backend authorization.
- `frontend/src/lib/ssr-data.jsx`: access to loader data in pages.
- `frontend/src/lib/store-theme.js`: default theme, CSS variables, apply theme on client, server variables.
- `frontend/src/context/BrandContext.jsx`: shared brand name/logo state; listens to brand update events.
- `frontend/src/components/Navbar.jsx`, `SiteFooter.jsx`, `AuthShell.jsx`: brand-aware shared chrome/auth layout.
- `frontend/src/components/CouponStrip.jsx`: homepage offers, coupon copy action, expiry/minimum display and shop link.
- `frontend/src/components/ProductCard.jsx`, `ProductRow.jsx`, `FeaturedCarousel.jsx`: reusable catalog presentation/actions.
- `frontend/src/components/ChatWidget.jsx`: site-wide AI/support chat surface.
- `frontend/src/pages/Home.jsx`: homepage composition and product/category interactions.
- `frontend/src/pages/Checkout.jsx`: address/payment/coupon customer flow.
- `frontend/src/pages/ProductDetail.jsx`, `Search.jsx`, `Cart.jsx`, `Wishlist.jsx`, `Orders.jsx`, `Login.jsx`, `Register.jsx`: main customer workflows.
- `frontend/src/pages/admin/AdminLayout.jsx`: admin navigation/outlet.
- `frontend/src/pages/admin/AdminDashboard.jsx`, `AdminProducts.jsx`, `AdminCategories.jsx`, `AdminOrders.jsx`, `AdminCoupons.jsx`: administrative workflows.
- `frontend/src/pages/admin/AdminCustomization.jsx`: HSL color controls, previews, save/discard/reset.
- `frontend/src/pages/admin/AdminBrand.jsx`: brand name/logo editor; accepts PNG/JPG/SVG up to configured size limit.
- `frontend/src/index.css`, `frontend/tailwind.config.js`: global design tokens, responsive component styles, neutral/liquid-glass surfaces and admin controls.

## Main request flows

### SSR storefront

1. Request enters React Router `frontend/app/routes.js` and `routes/site.jsx` loader.
2. Loader fetches initial data from `API_URL` (server environment) and supplies an SSR data provider.
3. `root.jsx` independently loads global theme/brand and renders shared chrome.
4. Page uses loader data first; interactive changes use the frontend Axios API client.
5. Backend routers validate and query/update database via `get_db`.

### Authentication

1. Login page posts credentials to `/api/auth/login` through Axios.
2. `auth.py` checks stored password hash and returns tokens.
3. Zustand stores session; Axios adds bearer token and retries once after refresh when configured.
4. `ProtectedRoute.jsx` waits for persistence hydration before routing; FastAPI `require_roles` enforces permissions at the server.

### Guest shopping

1. Axios creates/reuses an anonymous session ID in browser storage/window session and sends `X-Session-Id`.
2. `addToCart.py`/`wishlists.py` use logged-in user identity when present; otherwise call `anonymous_store.py`.
3. Redis is preferred when available; fallback memory is per-process and not durable/shared.
4. Login flow can merge guest data into the signed-in account; checkout/order paths require authentication according to backend routes.

### Catalog, coupon and checkout

1. Product/category endpoints power SSR and catalog interactions.
2. Homepage site loader requests `/api/coupons/available`, so inactive/expired/exhausted coupons are omitted.
3. `CouponStrip.jsx` displays truthful discount/minimum/expiry terms; customer copies code and uses checkout flow.
4. Checkout validates coupon/stock again on backend and writes order/payment references. Do not rely on client totals.

### Appearance and brand

1. Root SSR loader retrieves `/api/theme` and `/api/brand`.
2. Theme colors become CSS custom properties; admin edits via `AdminCustomization.jsx`, persisted to `StoreSetting` through theme router.
3. Brand editor calls `/api/brand`; backend validates file encoding/type/size/SVG content and persists name/logo in `StoreSetting`.
4. Root `BrandProvider` supplies current identity to shared navigation/footer/auth components; admin publishes updates with a browser event.

### AI/recommendation

1. Page/widget calls `/api/ai/...`.
2. `ai.py` coordinates route-specific logic.
3. `app/ai/llm.py` adapts native Gemini `generateContent` requests, translates the app's tool schemas/calls to Gemini function declarations/responses, and retains admin-selected model plus Auto fallback behavior.
4. `app/ai/catalog_memory.py` keeps a warm in-process BM25-style catalog map. `rag.py` checks it first and uses MiniLM/FAISS embeddings as a semantic fallback; successful product mutations refresh both indexes, and app startup warms the catalog map.
5. `app/ai/agent.py` handles the store-specific assistant/tool workflow; `app/routers/ai.py` exposes chat, model settings, model listing, connection test, product descriptions, recommendations, and semantic-search APIs.
6. Admin Studio → AI engine reads/writes encrypted provider settings through `/api/ai/settings`; `/api/ai/settings/models` proxies Google's Models API and returns Gemini models advertising `generateContent`.
7. Auto is the default and tries discovered Flash-Lite models in preference order, falling back after model access/quota, service, or transient transport errors. An explicitly selected model is attempted alone.
8. The Models API does not reveal project free-tier eligibility. Flash-Lite is selected to prioritize lower-cost use, but admins must confirm model access, billing tier, and quotas in Google AI Studio.
9. Saving provider settings validates the effective key/model with a short Gemini generation request before persistence. A failed connection returns an error and leaves the new key unsaved; success returns the model used, then the admin page refreshes the live model list.
10. Gemini connection failures are translated into actionable setup guidance with the submitted API key redacted; don't log or return provider credentials.

## Environment and operational facts

- Root `.env` is local and contains secrets; never read/print/commit its values or copy them into docs.
- Required minimum settings: `DATABASE_URL`, `SECRET_KEY`, `ALGORITHM`; allow actual browser origin in `CORS_ORIGINS`.
- Optional vars include `REDIS_URL`, `GEMINI_API_KEY`, `GEMINI_MODEL`, embedding/index config, Stripe/payment credentials, and mail settings. Search the consuming module before setting a value; avoid assuming an integration is enabled from dependency presence alone.
- Default dev ports: frontend 5174; API 8000. Changing frontend origin requires matching CORS setting.
- Database product inspection instructions and full scratch deployment are in README.

## Change workflow

1. Find the page/component or router via codebase graph first.
2. Trace page → Axios endpoint → FastAPI handler → schema → model/database.
3. Check SSR loader and route metadata when changing public page data.
4. Check role guard on both UI and backend for protected behavior.
5. For guest state, inspect both Redis/fallback and login merge paths.
6. For catalog edits, inspect FAISS reindex hooks. For brand/theme/coupons, inspect both admin UI and public SSR consumer.
7. Update API contracts, docs, and memory when public behavior/configuration changes.
8. Build/verify only as requested by the current task; this memory is not a test plan.
