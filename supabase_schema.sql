-- USERS & PROFILES
CREATE TABLE accounts_user (
    id INTEGER PRIMARY KEY,
    password VARCHAR(255) NOT NULL,
    last_login TIMESTAMPTZ,
    is_superuser BOOLEAN NOT NULL,
    username VARCHAR(150) UNIQUE NOT NULL,
    first_name VARCHAR(150),
    last_name VARCHAR(150),
    email VARCHAR(255),
    is_staff BOOLEAN NOT NULL,
    is_active BOOLEAN NOT NULL,
    date_joined TIMESTAMPTZ NOT NULL
);

CREATE TABLE accounts_profile (
    id INTEGER PRIMARY KEY,
    student_id VARCHAR(50),
    contact_number VARCHAR(50),
    user_id INTEGER NOT NULL REFERENCES accounts_user(id)
);

-- CATALOG
CREATE TABLE catalog_category (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(255) UNIQUE NOT NULL
);

CREATE TABLE catalog_department (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(255) UNIQUE NOT NULL
);

CREATE TABLE catalog_product (
    id INTEGER PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price NUMERIC(10,2) NOT NULL,
    stock INTEGER NOT NULL,
    is_active BOOLEAN NOT NULL,
    category_id INTEGER NOT NULL REFERENCES catalog_category(id),
    department_id INTEGER NOT NULL REFERENCES catalog_department(id)
);

-- CART
CREATE TABLE cart_cart (
    id INTEGER PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    is_active BOOLEAN NOT NULL,
    user_id INTEGER NOT NULL REFERENCES accounts_user(id)
);

CREATE TABLE cart_cartitem (
    id INTEGER PRIMARY KEY,
    quantity INTEGER NOT NULL,
    cart_id INTEGER NOT NULL REFERENCES cart_cart(id),
    product_id INTEGER NOT NULL REFERENCES catalog_product(id)
);

-- ORDERS
CREATE TABLE orders_order (
    id INTEGER PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    status VARCHAR(50) NOT NULL,
    payment_method VARCHAR(50) NOT NULL,
    transaction_id VARCHAR(100),
    user_id INTEGER NOT NULL REFERENCES accounts_user(id),
    order_ref VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE orders_orderitem (
    id INTEGER PRIMARY KEY,
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(10,2) NOT NULL,
    order_id INTEGER NOT NULL REFERENCES orders_order(id),
    product_id INTEGER NOT NULL REFERENCES catalog_product(id)
);
