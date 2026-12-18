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

## Run locally from scratch (Windows PowerShell)

This section starts the API and the server-rendered storefront in development mode. Keep the API and frontend running in two separate PowerShell windows. Prerequisites: Python 3.11 or later, Node.js 20 or later (npm is included with Node), and internet access for the first package installation. Redis is optional.

### 1. Open the project folder

Open PowerShell in the repository root (the folder containing `app`, `frontend`, and `requirements.txt`). If you have not already cloned or extracted the project, do that first, then change into the extracted folder:

```powershell
Set-Location "C:\path\to\Ecommerce-App-main"
```

### 2. Create the Python environment and install the API packages

Run these commands from the repository root:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks environment activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that window and activate again. This only changes the current PowerShell process.

### 3. Configure local environment variables

Create `.env` from the safe template, then edit it:

```powershell
Copy-Item .env.example .env
notepad .env
```

Set a unique `SECRET_KEY` (generate one with `python -c "import secrets; print(secrets.token_urlsafe(48))"`). The local SQLite URL and frontend CORS origin can stay as shown in the template. Keep `.env` private; it contains local configuration and must not be committed or shared. Optional AI, Redis, email, and payment settings are only needed when using those features. Gemini can also be configured in Admin Studio → AI engine.

### 4. Start the backend API

In the first PowerShell window, still at the repository root with `.venv` activated, run:

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Leave this window open. Confirm the API is running at [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health); interactive API docs are at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). The application creates any missing SQLAlchemy tables during startup.

### 5. Install and start the storefront

Open a second PowerShell window. Go to the frontend directory and install from its lock file:

```powershell
Set-Location "C:\path\to\Ecommerce-App-main\frontend"
npm ci
npm run dev -- --host 127.0.0.1 --port 5174
```

Leave this window open and visit [http://localhost:5174](http://localhost:5174). React Router runs in framework mode with server-side rendering enabled. Its API client uses `http://localhost:8000` by default, so the backend must also be running.

### 6. (Optional) Add demo products or an administrator

Run these from a third PowerShell window at the repository root with the Python environment activated. Seed the sample catalog with:

```powershell
python scripts/seed_database.py
```

Create an admin account with:

```powershell
python -m app.scripts.create_admin admin@example.com "Use-A-Unique-Long-Password"
```

Replace the example email and password with your own local credentials. See [Admin accounts](#admin-accounts) for how the bootstrap command handles existing accounts.

### 7. Stop the local servers

Press `Ctrl+C` in each server window. The SQLite database is stored in `shopwave.db` in the repository root; keep or back it up if you want to preserve local data.

### Use different local ports

The defaults are API `8000` and storefront `5174`. For example, to move the API to `8001`, start it with `--port 8001`, then create `frontend/.env` containing `VITE_API_URL=http://localhost:8001` and restart Vite. To move the storefront to `5175`, use `--port 5175` in the Vite command and change the backend `.env` value to `CORS_ORIGINS=http://localhost:5175`. Vite's configured default port is strict, so use the explicit port command above.

### Troubleshooting

- **`ModuleNotFoundError: No module named 'app'`:** run Uvicorn from the repository root, not from `frontend`, and activate the root `.venv` first.
- **Port already in use:** stop the existing process or choose another port and update `VITE_API_URL`/`CORS_ORIGINS` to match.
- **The storefront loads but API requests fail:** check the API health URL, confirm `VITE_API_URL` points to the API, then ensure `CORS_ORIGINS` contains the storefront's exact origin including its port.
- **AI chat is unavailable:** the storefront works without an AI key. Configure a valid Gemini key in Admin Studio → AI engine; AI calls also require network access.
- **Redis is not installed:** basic local use still works. Without Redis, anonymous cart and wishlist data uses process-local memory and is not durable across restarts or multiple workers.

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

This repository currently creates tables with `Base.metadata.create_all`; it does not provide a formal Alembic migration workflow. Back up the database before upgrading production data or changing models.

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
