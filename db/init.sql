-- ═══════════════════════════════════════════════════════════
--  FutStore - Schema de Base de Datos
-- ═══════════════════════════════════════════════════════════

CREATE TABLE users (
    id           SERIAL PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    email        VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role         VARCHAR(20) NOT NULL DEFAULT 'customer',
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE products (
    id         SERIAL PRIMARY KEY,
    name       VARCHAR(150) NOT NULL,
    team       VARCHAR(100) NOT NULL,
    liga       VARCHAR(100) NOT NULL,
    price      NUMERIC(10,2) NOT NULL CHECK (price > 0),
    image_url  VARCHAR(500) DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE product_sizes (
    id         SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    size       VARCHAR(10) NOT NULL,
    stock      INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    UNIQUE(product_id, size)
);

CREATE TABLE cart_items (
    id         SERIAL PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    size       VARCHAR(10) NOT NULL,
    quantity   INTEGER NOT NULL DEFAULT 1 CHECK (quantity > 0),
    UNIQUE(user_id, product_id, size)
);

CREATE TABLE orders (
    id         SERIAL PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id),
    total      NUMERIC(10,2) NOT NULL,
    status     VARCHAR(30) NOT NULL DEFAULT 'completado',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_items (
    id         SERIAL PRIMARY KEY,
    order_id   INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id),
    size       VARCHAR(10) NOT NULL,
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10,2) NOT NULL
);

-- ═══════════════════════════════════════════════════════════
--  Productos de prueba
-- ═══════════════════════════════════════════════════════════
INSERT INTO products (name, team, liga, price, image_url) VALUES
('Playera Local 2024/25',    'FC Barcelona',          'LaLiga',         899.00, 'https://placehold.co/300x350/a50044/ffffff?text=Barcelona'),
('Playera Local 2024/25',    'Real Madrid CF',        'LaLiga',         899.00, 'https://placehold.co/300x350/e8e8e8/000000?text=Real+Madrid'),
('Playera Visitante 2024/25','FC Barcelona',          'LaLiga',         849.00, 'https://placehold.co/300x350/003da5/ffffff?text=Barça+Visit'),
('Playera Local 2024/25',    'Atlético de Madrid',    'LaLiga',         880.00, 'https://placehold.co/300x350/cb3524/ffffff?text=Atlético'),
('Playera Local 2024/25',    'Manchester City',       'Premier League', 950.00, 'https://placehold.co/300x350/6cabdd/ffffff?text=Man+City'),
('Playera Local 2024/25',    'Liverpool FC',          'Premier League', 950.00, 'https://placehold.co/300x350/c8102e/ffffff?text=Liverpool'),
('Playera Local 2024/25',    'Arsenal FC',            'Premier League', 940.00, 'https://placehold.co/300x350/ef0107/ffffff?text=Arsenal'),
('Playera Local 2024/25',    'Paris Saint-Germain',   'Ligue 1',        920.00, 'https://placehold.co/300x350/004170/ffffff?text=PSG'),
('Playera Local 2024/25',    'Bayern München',        'Bundesliga',     930.00, 'https://placehold.co/300x350/dc052d/ffffff?text=Bayern'),
('Playera Local 2024/25',    'Borussia Dortmund',     'Bundesliga',     910.00, 'https://placehold.co/300x350/fde100/000000?text=Dortmund'),
('Playera Local 2024/25',    'Juventus FC',           'Serie A',        890.00, 'https://placehold.co/300x350/000000/ffffff?text=Juventus'),
('Playera Local 2024/25',    'Club América',          'Liga MX',        750.00, 'https://placehold.co/300x350/ffcd00/000000?text=América'),
('Playera Local 2024/25',    'Deportivo Guadalajara', 'Liga MX',        750.00, 'https://placehold.co/300x350/cc0000/ffffff?text=Chivas'),
('Playera Local 2024/25',    'Cruz Azul',             'Liga MX',        750.00, 'https://placehold.co/300x350/003087/ffffff?text=Cruz+Azul'),
('Playera Especial 2024/25', 'Club América',          'Liga MX',        799.00, 'https://placehold.co/300x350/004c97/ffcd00?text=América+Esp');

-- Tallas para cada producto
DO $$
DECLARE pid INTEGER;
BEGIN
    FOR pid IN SELECT id FROM products LOOP
        INSERT INTO product_sizes (product_id, size, stock) VALUES
            (pid, 'S',  FLOOR(RANDOM()*10 + 5)::int),
            (pid, 'M',  FLOOR(RANDOM()*15 + 8)::int),
            (pid, 'L',  FLOOR(RANDOM()*12 + 5)::int),
            (pid, 'XL', FLOOR(RANDOM()*8  + 3)::int);
    END LOOP;
END $$;

-- Nota: el usuario admin se crea automáticamente por Flask al iniciar.
-- Credenciales: admin@futstore.com / admin123
