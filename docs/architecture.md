# Brew & Bloom – System Architecture

## 1. High-Level Design
Brew & Bloom uses a decoupled three-tier architecture:
1. **Presentation Layer (Two Separate Streamlit Apps)**:
   - `frontend/customer_app.py` (Port `8501`): Customer ordering, live tracking, reservations, profile, reviews, and notifications.
   - `frontend/admin_app.py` (Port `8502`): Kitchen/barista order queue, menu/inventory control, reservations, analytics, and CSV reports.
2. **Application & Real-Time Layer (FastAPI)**:
   - `backend/main.py` (Port `8000`): Exposes REST APIs (`/api/*`) for transactional operations and `/ws` for persistent WebSocket connections.
   - **JWT Role-Based Access Control**: Customers receive `role=customer` tokens; Admins receive `role=admin` tokens enforced by `require_admin`.
3. **Persistence Layer (MySQL + SQLAlchemy)**:
   - Shared relational database (`brew_and_bloom`) with InnoDB transactions, foreign keys, and recipe-based ingredient stock deduction.

## 2. Real-Time Two-Way WebSocket Flow
Each Streamlit session spawns a lightweight background `WebSocketClientWorker` thread (`frontend/components/ws_listener.py`) connected to `ws://127.0.0.1:8000/ws?token=<JWT>`.
- **Order Placed**: Customer submits `POST /api/orders` -> FastAPI validates prices & deducts inventory in MySQL -> `ws_manager.broadcast_to_admins("new_order", ...)` pushes the order to all connected Admin dashboards immediately.
- **Order Status Updated**: Admin calls `PATCH /api/orders/{id}/status` -> FastAPI validates state transition -> MySQL updates -> `ws_manager.send_to_customer(user_id, "order_status_updated", ...)` updates the Customer's Live Order Tracking view.
- **Menu / Availability / Inventory / Reservations**: All mutations persist to MySQL and broadcast targeted WebSocket events (`menu_updated`, `inventory_alert`, `reservation_created`, `reservation_updated`, `notification`).
