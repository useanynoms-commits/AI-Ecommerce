# E-Commerce — Full-Stack Storefront

A server-rendered storefront with a FastAPI API, SQL database, customer accounts, cart and wishlist, checkout, admin studio, and optional AI shopping features. The frontend runs on port `5174` in development; the API runs on `8000`.

## Technology stack

| Part | Technologies actually used |
|---|---|
| Browser UI | React 18, React Router 7 framework mode (SSR), Vite 5, Tailwind CSS 3, custom CSS |
| Frontend state and requests | Zustand 4, Axios 1, React Hot Toast, Lucide React |
| Backend | Python, FastAPI, Uvicorn, Pydantic, SQLAlchemy |
| Database | SQLite by default (`shopwave.db`); SQLAlchemy URL permits other compatible databases |
| Authentication | JWT access/refresh tokens via python-jose, bcrypt/passlib password hashing, role checks |
| Anonymous cart and wishlist | Redis when `REDIS_URL` is available; in-process memory fallback |
| Background tasks | Celery with Redis broker/backend (optional) |
| AI features | Google Gemini API for hosted LLM, Sentence Transformers MiniLM embeddings, FAISS, NumPy |
| Payments | Checkout integration in `app/routers/checkout.py`; configure and verify the provider there before production |
| Media | FastAPI `/uploads` static mount; uploaded files in local `uploads/` |

## First-time startup (Windows)

This builds and runs the production storefront locally alongside the API. Install Python 3.11 or newer and Node.js 20 or newer first. Run the commands below in PowerShell from the project folder (the folder containing `app`, `frontend`, and `requirements.txt`). Internet access is needed to download the packages the first time.

### 1. Install dependencies and build the storefront

If `.env` already exists, leave it in place and omit the `Copy-Item` line below.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
Set-Location frontend
npm ci
npm run build
Set-Location ..
```

The example `.env` is ready for local use; no extra configuration is needed to start the app. It uses a local SQLite database and a local-only signing key. Do not use the example key for a public deployment. The base requirements install only what the API needs to start. Redis/Celery workers and local semantic-search packages are optional; install them when needed with `python -m pip install -r requirements-services.txt` and `python -m pip install -r requirements-ai.txt`.

### 2. Start the API and storefront

Open two PowerShell windows in the project folder. In the first window, start the API:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In the second window, start the built storefront:

```powershell
Set-Location frontend
npm run start
```

Open [http://localhost:3000](http://localhost:3000). The API health check is at [http://localhost:8000/health](http://localhost:8000/health). Keep both windows open while using the app; press `Ctrl+C` in each window to stop the servers. The API creates the local SQLite database and its tables on startup.

To rebuild after frontend changes, run `npm run build` again from `frontend` before starting the storefront.

## Free web deployment (Netlify + Render + Neon)

This deploys the React Router storefront to Netlify, the FastAPI API to Render, and PostgreSQL to Neon. Netlify serves the storefront through its React Router serverless adapter; the API remains a separate Python service.

### 1. Push the repository to GitHub

Commit and push the project, including `netlify.toml`, `requirements.txt`, and the frontend lockfile. Do not commit `.env`; set production secrets in the hosting dashboards.

### 2. Create a Neon database

Create a PostgreSQL project on [Neon](https://neon.tech/) and copy its connection string. The API uses Psycopg 3 for PostgreSQL connections, including Neon.

### 3. Deploy the API on Render

Create a Render **Web Service** from the repository with these settings:

| Setting | Value |
|---|---|
| Root Directory | *(leave blank)* |
| Runtime | Python |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Instance Type | Free |

The base requirements intentionally omit the large local embedding stack to keep the free API deployment smaller. Product search falls back to keyword matching without those packages. Install `requirements-ai.txt` only when deploying on a host with enough disk and memory for PyTorch and Sentence Transformers.

Add these environment variables in Render. Generate `SECRET_KEY` locally with `python -c "import secrets; print(secrets.token_urlsafe(48))"`; use this new value for deployment, not the local example key.

| Variable | Value |
|---|---|
| `PYTHON_VERSION` | `3.12.11` |
| `DATABASE_URL` | Neon connection string |
| `SECRET_KEY` | Newly generated secret |
| `ALGORITHM` | `HS256` |
| `CORS_ORIGINS` | Add the Netlify site URL after step 4 |

After deployment, note the API URL (for example, `https://your-api.onrender.com`) and confirm `/health` returns `{"status":"ok","database":"ok"}`.

### 4. Deploy the storefront on Netlify

Import the same GitHub repository as a Netlify site. The checked-in `netlify.toml` sets the `frontend` base directory and production build. In the Netlify environment settings, add both variables below with the Render API URL:

| Variable | Value |
|---|---|
| `VITE_API_URL` | `https://your-api.onrender.com` |
| `API_URL` | `https://your-api.onrender.com` |

Deploy the site and note its URL (for example, `https://your-store.netlify.app`).

### 5. Allow the storefront to call the API

Set the Render `CORS_ORIGINS` environment variable to the exact Netlify origin, with no trailing slash, for example `https://your-store.netlify.app`. Save and redeploy the API.

### 6. Add the sample catalog to Neon

A new database has no products. From PowerShell in the repository root, temporarily point the local seed script at Neon and run it once:

```powershell
$env:DATABASE_URL = "<Neon connection string>"
.\.venv\Scripts\python.exe scripts\seed_database.py
Remove-Item Env:DATABASE_URL
```

The seed script inserts or updates the sample products. Do not pass `--wipe`.

The free plans are suitable for a demo or small project: Render services sleep when idle, and Netlify pauses projects that reach the free plan's monthly credit limit. Files written to Render's local filesystem, including uploads, are temporary; uploaded product images need external object storage if they must persist.

## Production build and deployment

1. Provision a supported Python runtime, Node.js runtime, persistent database, and a persistent media directory. Use HTTPS and a production-grade secret manager.
2. Set backend environment variables on the host. Use a unique random `SECRET_KEY`, a persistent `DATABASE_URL`, and `CORS_ORIGINS` with the exact public frontend origin. Configure Redis, AI, payments, and mail only when those services are available.
3. Install the backend and start it from the repository root:

   ```bash
   python -m pip install -r requirements.txt
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

   Put a TLS-terminating reverse proxy in front of the API. Keep `uploads/` and the database persistent and backed up. For PostgreSQL, install its SQLAlchemy DB driver in the deployment environment and set the correct SQLAlchemy URL.
4. Build and serve the React Router SSR app:

   ```bash
   cd frontend
   npm ci
   npm run build
   npm run start
   ```

   Configure the host's `PORT` and `VITE_API_URL`/`API_URL` as needed and ensure frontend server requests can reach the API. Route browser origins through HTTPS and permit that origin in backend CORS.
5. Create an admin account using the instructions below, then sign in and add products/categories/coupons in Studio. Verify health, sign-in, product listing, checkout configuration, uploads, and logs before launch.

The API creates missing tables with `Base.metadata.create_all`. Startup also applies simple missing-column changes to SQLite only; PostgreSQL schema changes need a database migration before deploying updated models. The project does not yet include Alembic. Back up production data before schema changes.

## Admin accounts

Run from the repository root with the project's Python environment active:

```powershell
python -m app.scripts.create_admin admin@example.com "Use-A-Unique-Long-Password"
```

The script creates an admin when the email is new. If the email exists, it promotes that account to `admin` and replaces its password. Protect the terminal/history and never reuse a real account password in documentation. To change an admin password, run the same command for that email with the new password. To manage users/roles, inspect `app/routers/users.py` and role guards in `app/routers/Oauth2.py`; the script is the supported admin bootstrap path.

## View products in the database

The default SQLite database is `shopwave.db` in the repository root. The API also exposes products at `http://localhost:8000/api/products` and interactive schemas at `/docs`.

With Python dependencies installed, print product rows without needing a separate SQLite CLI:

```powershell
python -c "from app.database import SessionLocal; from app.models.models import Product; db=SessionLocal(); [print(p.id, p.name, p.price, p.stock, p.category) for p in db.query(Product).order_by(Product.id).all()]; db.close()"
```

For raw SQL, open `shopwave.db` with a SQLite browser or use Python's `sqlite3` module. Product/category tables are declared in `app/models/models.py`. Never point inspection tools at a production database unless authorized.

## Where features live

- Storefront routes and SSR loaders: `frontend/app/routes.js`, `frontend/app/routes/site.jsx`, `frontend/app/root.jsx`.
- Customer/admin screens: `frontend/src/pages/` and `frontend/src/pages/admin/`.
- Shared layout/widgets: `frontend/src/components/`; store branding and appearance settings are loaded through root SSR and the corresponding admin panels.
- Browser API/auth/session behavior: `frontend/src/api/client.js`; auth/cart state: `frontend/src/store/`.
- API startup and router registration: `app/main.py`; database sessions: `app/database.py`.
- Tables/relationships: `app/models/models.py`; API contracts: `app/schemas/schemas.py`; HTTP handlers: `app/routers/`.
- AI retrieval and chat: `app/ai/`; HTTP entry points: `app/routers/ai.py`.
- Gemini uses Google's native `generateContent` endpoint with native function calling. Product discovery checks a warm in-memory catalog index before the MiniLM/FAISS semantic fallback; the storefront chat component is unchanged.
- Admin bootstrap and sample catalog: `app/scripts/create_admin.py`, `scripts/seed_database.py`.
- More detailed study notes and feature workflows: [`docs/PROJECT_DOCUMENTATION.md`](docs/PROJECT_DOCUMENTATION.md) and [`CODEBASE_MEMORY.md`](CODEBASE_MEMORY.md).

## Notes

- Never commit `.env`, database backups, tokens, or production secrets.
- Redis is used for anonymous shopping data when configured; fallback memory is process-local and is not durable across restarts or multiple workers.
- AI model downloads may require network access and local disk space. Gemini-generated responses need a valid Gemini API key; local embeddings use FAISS and Sentence Transformers.
- SEO metadata and SSR make pages indexable; ranking position is controlled by search engines and is not guaranteed.
