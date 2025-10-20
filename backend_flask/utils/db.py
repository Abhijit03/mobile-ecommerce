# Database connection 
import sqlite3
import os

def get_db_connection():
    """Create and return a database connection"""
    db_path = 'mobile_ecommerce.db'
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with all required tables"""
    from models.user_model import init_users_table
    from models.product_model import init_products_table
    
    init_users_table()
    init_products_table()
    
    print("Database initialized successfully!")

if __name__ == '__main__':
    init_db()