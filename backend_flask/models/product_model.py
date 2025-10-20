# Product model 
from utils.db import get_db_connection

def init_products_table():
    """Initialize the products table"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            category TEXT NOT NULL,
            stock INTEGER DEFAULT 0,
            image_url TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            total_amount REAL NOT NULL,
            shipping_address TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Create order_items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # Insert sample products
    sample_products = [
        ('iPhone 14', 'Latest iPhone with advanced features', 999.99, 'Electronics', 50, '/api/products/images/iphone14.jpg'),
        ('Samsung Galaxy S23', 'Powerful Android smartphone', 899.99, 'Electronics', 30, '/api/products/images/galaxyS23.jpg'),
        ('MacBook Pro', 'Professional laptop for work and creativity', 1999.99, 'Electronics', 20, '/api/products/images/macbookpro.jpg'),
        ('Nike Air Max', 'Comfortable running shoes', 129.99, 'Fashion', 100, '/api/products/images/airmax.jpg'),
        ('Coffee Maker', 'Automatic coffee brewing machine', 79.99, 'Home', 25, '/api/products/images/coffeemaker.jpg')
    ]
    
    cursor.execute('SELECT COUNT(*) FROM products')
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            'INSERT INTO products (name, description, price, category, stock, image_url) VALUES (?, ?, ?, ?, ?, ?)',
            sample_products
        )
    
    conn.commit()
    conn.close()

class Product:
    def __init__(self, id, name, description, price, category, stock, image_url, created_at):
        self.id = id
        self.name = name
        self.description = description
        self.price = price
        self.category = category
        self.stock = stock
        self.image_url = image_url
        self.created_at = created_at
    
    @staticmethod
    def get_all():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM products')
        products = cursor.fetchall()
        conn.close()
        return [Product(**dict(product)) for product in products]
    
    @staticmethod
    def get_by_id(product_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
        product_data = cursor.fetchone()
        conn.close()
        
        if product_data:
            return Product(**dict(product_data))
        return None