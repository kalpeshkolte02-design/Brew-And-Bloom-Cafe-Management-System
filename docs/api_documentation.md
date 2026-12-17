# Brew & Bloom – API Documentation

Interactive Swagger UI is available at **`http://127.0.0.1:8000/docs`** when the FastAPI server is running.

## Key Endpoints Summary

### Health & System
- `GET /api/health` — Backend & MySQL connectivity status.

### Authentication (`/api/auth`)
- `POST /api/auth/register` — Register a new customer account (returns JWT).
- `POST /api/auth/login` — Authenticate customer or admin (returns JWT).
- `GET /api/auth/me` / `PUT /api/auth/me` — Read or update current user profile.
- `POST /api/auth/change-password` — Change password.

### Menu & Categories (`/api/menu`)
- `GET /api/menu/categories` — List categories.
- `POST /api/menu/categories`, `PUT /api/menu/categories/{id}`, `DELETE /api/menu/categories/{id}` — Admin category management.
- `GET /api/menu/products` — Filterable menu explorer (`category_id`, `search`, `featured_only`, `available_only`).
- `GET /api/menu/products/{id}` — Product details with live stock & rating.
- `POST /api/menu/products`, `PUT /api/menu/products/{id}`, `DELETE /api/menu/products/{id}` — Admin product management (broadcasts `menu_updated`).

### Orders (`/api/orders`)
- `POST /api/orders` — Place order with server-side pricing & inventory deduction (broadcasts `new_order`).
- `GET /api/orders/my` — Customer order history.
- `GET /api/orders/{id}` — Single order details (owner or admin only).
- `GET /api/orders` — Admin order queue.
- `PATCH /api/orders/{id}/status` — Admin status transition (`pending -> confirmed -> preparing -> ready -> completed`, or `cancelled`). Broadcasts `order_status_updated`.

### Reservations (`/api/reservations`)
- `POST /api/reservations` — Book table with conflict & capacity checks.
- `GET /api/reservations/my` — Customer reservations.
- `POST /api/reservations/{id}/cancel` — Cancel reservation.
- `GET /api/reservations` / `PATCH /api/reservations/{id}` — Admin reservation management & table assignment.

### Inventory, Promos, Reviews, Customers, Notifications, Analytics
- `/api/inventory` — Admin ingredient CRUD & `POST /api/inventory/{id}/restock`.
- `/api/promos` — `GET /api/promos/validate` + Admin CRUD.
- `/api/reviews` — Public visible reviews, customer `POST`, admin `PATCH` reply/moderation.
- `/api/customers` — Admin customer directory & active toggle.
- `/api/notifications` — List & mark read.
- `/api/analytics/dashboard`, `/api/analytics/reports/csv`, `/api/analytics/settings`.
- `WS /ws?token=<JWT>` — Real-time two-way WebSocket channel.
