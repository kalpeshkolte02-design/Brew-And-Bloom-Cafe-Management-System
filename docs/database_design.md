# Brew & Bloom – Database Design

The relational schema in `database/schema.sql` and `backend/models/` consists of 12 InnoDB tables using `utf8mb4_unicode_ci`:

| Table | Purpose | Key Relationships |
|---|---|---|
| `users` | Customers and Admins with bcrypt password hashes | 1:N with `orders`, `reservations`, `reviews`, `notifications` |
| `categories` | Menu groupings (Espresso & Coffee, Specialty Teas, etc.) | 1:N with `products` |
| `products` | Café menu items, pricing, prep time, availability | N:1 `categories`, 1:N `product_ingredients` |
| `ingredients` | Raw stock items with reorder thresholds and suppliers | 1:N `product_ingredients` |
| `product_ingredients` | Recipe mapping (ingredient quantity per product unit) | N:1 `products`, N:1 `ingredients` |
| `promos` | Discount codes (% or fixed), min spend, usage limits | Referenced by `orders.promo_code` |
| `orders` | Server-calculated totals, order type, payment, status | N:1 `users`, 1:N `order_items` |
| `order_items` | Line items with snapshot `unit_price` and `line_total` | N:1 `orders`, N:1 `products` |
| `reservations` | Table bookings with date, time slot, party size, table # | N:1 `users` |
| `reviews` | Ratings (1–5), comments, and official admin replies | N:1 `users`, optional N:1 `products`, `orders` |
| `notifications` | Persistent alerts for customers and admins | Optional N:1 `users` |
| `cafe_settings` | Operational key-value settings (hours, address, tax) | Standalone config table |

## Security & Integrity Guarantees
- **Server-Side Pricing**: The backend ignores any client-submitted prices and calculates `subtotal`, `discount_amount`, `tax_amount`, and `total_amount` directly from `products.price` and `promos`.
- **Atomic Inventory Deduction**: `validate_and_deduct_inventory()` checks all required ingredients before committing an order, rolling back if any ingredient is insufficient.
- **Reservation Conflict Prevention**: Prevents duplicate customer bookings in the same slot, enforces `MAX_TABLES` capacity per slot, and prevents assigning the same table number twice in the same slot.
