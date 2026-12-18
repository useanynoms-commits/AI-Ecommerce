# Shopwave — Frontend

React + Vite + Tailwind + Zustand client for the Shopwave FastAPI backend.

## Setup

For the complete first-time setup, including the API, see the [root README](../README.md#first-time-startup-windows). From this folder, install the frontend packages, build the production storefront, and start it with:

```bash
npm ci
npm run build
npm run start
```

The storefront is available at http://localhost:3000. The API must also be running at http://localhost:8000.

## Features

- Authentication with JWT access + refresh tokens (auto-refresh via Axios interceptor)
- Product browsing, category filter, search
- Product detail with ratings (5 stars) and comments
- Cart (persistent on backend, syncs across sessions)
- Stripe Checkout — redirects to Stripe, confirms on return
- Order history, wishlist
- Admin dashboard (visible if logged-in user is `admin` or `seller`):
  - Product CRUD with image upload
  - Category management
  - Order list

## Routes

| Path | Purpose |
| --- | --- |
| `/` | Home + category filter |
| `/search` | Live product search |
| `/product/:id` | Product detail, ratings, comments |
| `/cart` | Cart + checkout |
| `/checkout/success` | Stripe success callback |
| `/checkout/cancel` | Stripe cancel callback |
| `/orders` | Order history |
| `/wishlist` | Saved items |
| `/login`, `/register` | Auth |
| `/admin/*` | Admin dashboard (roles: admin, seller) |

## Build

```bash
npm run build
npm run start
```
