# REC Canteen Connect - Database Architecture & ER Documentation

**Rajalakshmi Engineering College (REC), Chennai**  
Department of Computer Science & Design (CSD)

---

## 1. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    ROLES ||--o{ USER_ROLES : "assigned to"
    USERS ||--o{ USER_ROLES : "holds"
    USERS ||--o{ CARTS : "owns"
    USERS ||--o{ ORDERS : "places"
    
    CANTEENS ||--o{ PRODUCTS : "offers"
    CANTEENS ||--o{ ORDERS : "fulfils"
    CANTEENS ||--o{ CARTS : "assigned to"
    
    CATEGORIES ||--o{ PRODUCTS : "classifies"
    
    PRODUCTS ||--|| INVENTORY : "tracked by"
    PRODUCTS ||--o{ INVENTORY_TRANSACTIONS : "logs stock changes"
    PRODUCTS ||--o{ CART_ITEMS : "added as"
    PRODUCTS ||--o{ ORDER_ITEMS : "ordered as"
    
    CARTS ||--o{ CART_ITEMS : "contains"
    
    ORDERS ||--o{ ORDER_ITEMS : "consists of"
    ORDERS ||--|| QUEUE_TOKENS : "generates"
    ORDERS ||--o{ PAYMENTS : "paid via"
    ORDERS ||--o{ ORDER_STATUS_HISTORY : "tracks transitions"
    
    USERS ||--o{ AUDIT_LOGS : "triggers"

    USERS {
        int id PK
        varchar full_name
        varchar email UK
        varchar password_hash
        varchar student_id
        varchar department
        boolean is_active
        timestamp created_at
    }

    CANTEENS {
        int id PK
        varchar name
        varchar slug UK
        varchar code UK
        varchar location
        varchar opening_time
        varchar closing_time
        boolean is_active
    }

    PRODUCTS {
        int id PK
        int canteen_id FK
        int category_id FK
        varchar name
        numeric price
        numeric discount_price
        boolean is_veg
        int prep_time_minutes
        boolean is_active
    }

    INVENTORY {
        int id PK
        int product_id FK
        int quantity
        int low_stock_threshold
        boolean is_sold_out
        timestamp last_restocked_at
    }

    ORDERS {
        int id PK
        varchar order_number UK
        int user_id FK
        int canteen_id FK
        numeric subtotal
        numeric tax_fee
        numeric total_amount
        varchar payment_status
        varchar order_status
        varchar payment_method
        int estimated_prep_minutes
        timestamp created_at
    }

    ORDER_ITEMS {
        int id PK
        int order_id FK
        int product_id FK
        varchar product_name
        numeric unit_price
        int quantity
        numeric subtotal
    }

    QUEUE_TOKENS {
        int id PK
        int order_id FK
        varchar token_number UK
        varchar canteen_code
        int sequence_number
        text qr_data
        boolean is_called
        timestamp created_at
    }

    PAYMENTS {
        int id PK
        int order_id FK
        varchar payment_reference UK
        numeric amount
        varchar payment_method
        varchar status
        timestamp verified_at
    }
```

---

## 2. Normalization Analysis (1NF, 2NF, 3NF)

### First Normal Form (1NF)
- **Atomic attributes**: Every table contains single-valued scalar attributes. No repeating groups, arrays, or comma-separated lists (e.g., each ordered item is an individual row in `order_items` rather than a delimited string in `orders`).
- **Primary keys**: Every table explicitly declares a primary key (`id` or composite PK `(user_id, role_id)`).
- **Unique column names**: All fields within each relation possess distinct, unambiguous names.

### Second Normal Form (2NF)
- The schema satisfies 1NF.
- **Full functional dependency**: In all tables with composite primary keys (e.g., `user_roles(user_id, role_id)` and `cart_items(cart_id, product_id)`), every non-prime attribute (such as `cart_items.quantity`) is fully dependent on the entire primary key, with zero partial dependencies.

### Third Normal Form (3NF) & Historical Snapshotting
- The schema satisfies 2NF.
- **No transitive dependencies**: Non-key attributes depend only on the primary key, not on other non-key attributes. For instance, `orders` stores `canteen_id` directly rather than deriving it transitively through user or payment relations.
- **Intentional Snapshot Design**: In `order_items`, the fields `product_name` and `unit_price` are captured at the exact moment the order is placed. This prevents future product renames or price fluctuations from retroactively altering historical financial accounting and tax records.

---

## 3. Sample Advanced SQL Queries

### A. Real-Time Canteen Sales & Queue Analytics (Aggregation & Joins)
```sql
SELECT 
    c.id AS canteen_id,
    c.name AS canteen_name,
    c.code AS canteen_code,
    COUNT(o.id) AS total_orders_today,
    COUNT(CASE WHEN o.order_status = 'Preparing' THEN 1 END) AS preparing_count,
    COUNT(CASE WHEN o.order_status = 'Ready for Pickup' THEN 1 END) AS ready_count,
    COALESCE(SUM(CASE WHEN o.payment_status = 'Paid' THEN o.total_amount ELSE 0 END), 0) AS verified_revenue_inr
FROM canteens c
LEFT JOIN orders o ON c.id = o.canteen_id 
    AND o.created_at::date = CURRENT_DATE
WHERE c.is_active = TRUE
GROUP BY c.id, c.name, c.code
ORDER BY verified_revenue_inr DESC;
```

### B. High-Demand & Low-Stock Alerts (Inventory Join)
```sql
SELECT 
    p.id AS product_id,
    p.name AS product_name,
    c.name AS canteen_name,
    i.quantity AS current_stock,
    i.low_stock_threshold,
    CASE 
        WHEN i.quantity = 0 THEN 'OUT_OF_STOCK'
        WHEN i.quantity <= i.low_stock_threshold THEN 'LOW_STOCK_WARNING'
        ELSE 'HEALTHY'
    END AS stock_status
FROM products p
JOIN canteens c ON p.canteen_id = c.id
JOIN inventory i ON p.id = i.product_id
WHERE i.quantity <= i.low_stock_threshold
ORDER BY i.quantity ASC;
```

### C. Hourly Order Peak Distribution (Window & Date Aggregation)
```sql
SELECT 
    EXTRACT(HOUR FROM o.created_at) AS order_hour,
    COUNT(o.id) AS order_volume,
    ROUND(AVG(o.total_amount), 2) AS average_order_value,
    SUM(COUNT(o.id)) OVER (ORDER BY EXTRACT(HOUR FROM o.created_at)) AS cumulative_orders
FROM orders o
WHERE o.created_at >= CURRENT_DATE - INTERVAL '7 days'
GROUP BY EXTRACT(HOUR FROM o.created_at)
ORDER BY order_hour ASC;
```
