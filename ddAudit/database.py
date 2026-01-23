# database.py
import sqlite3
import os

DB_PATH = 'duka.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)  # Reset DB for clean rewrite
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            super_category TEXT NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT NOT NULL,
            bales_count INTEGER DEFAULT 0,
            units_per_bale INTEGER NOT NULL,
            units_count INTEGER DEFAULT 0,
            bale_cost REAL DEFAULT 0,
            selling_price REAL DEFAULT 0,
            retail_bale_price REAL DEFAULT 0          -- ← NEW
        )
    ''')
    
    c.execute('''
        CREATE TABLE sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER,
            bales_sold INTEGER DEFAULT 0,
            units_sold INTEGER DEFAULT 0,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (item_id) REFERENCES items(id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database initialized.")

init_db()