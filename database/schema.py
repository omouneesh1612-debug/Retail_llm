import sqlite3
import random

def init_sqlite_db():
    conn = sqlite3.connect('atliq_tshirts.db')
    cursor = conn.cursor()

    # Create Tables
    cursor.executescript('''
    DROP TABLE IF EXISTS discounts;
    DROP TABLE IF EXISTS t_shirts;
    
    CREATE TABLE t_shirts (
        t_shirt_id INTEGER PRIMARY KEY AUTOINCREMENT,
        brand TEXT CHECK(brand IN ('Van Huesen', 'Levi', 'Nike', 'Adidas')) NOT NULL,
        color TEXT CHECK(color IN ('Red', 'Blue', 'Black', 'White')) NOT NULL,
        size TEXT CHECK(size IN ('XS', 'S', 'M', 'L', 'XL')) NOT NULL,
        price INTEGER CHECK (price BETWEEN 10 AND 50),
        stock_quantity INTEGER NOT NULL,
        UNIQUE (brand, color, size)
    );

    CREATE TABLE discounts (
        discount_id INTEGER PRIMARY KEY AUTOINCREMENT,
        t_shirt_id INTEGER NOT NULL,
        pct_discount REAL CHECK (pct_discount BETWEEN 0 AND 100),
        FOREIGN KEY (t_shirt_id) REFERENCES t_shirts(t_shirt_id)
    );
    ''')

    # Randomly Populate t_shirts (Replaces the MySQL Procedure)
    brands = ['Van Huesen', 'Levi', 'Nike', 'Adidas']
    colors = ['Red', 'Blue', 'Black', 'White']
    sizes = ['XS', 'S', 'M', 'L', 'XL']
    
    records_inserted = 0
    while records_inserted < 100:
        brand = random.choice(brands)
        color = random.choice(colors)
        size = random.choice(sizes)
        price = random.randint(10, 50)
        stock = random.randint(10, 100)
        
        try:
            cursor.execute('''
                INSERT INTO t_shirts (brand, color, size, price, stock_quantity)
                VALUES (?, ?, ?, ?, ?)
            ''', (brand, color, size, price, stock))
            records_inserted += 1
        except sqlite3.IntegrityError:
            continue # Skip duplicates to maintain UNIQUE constraint

    # Insert Discounts
    discounts = [(1, 10), (2, 15), (3, 20), (4, 5), (5, 25), (6, 10), (7, 30), (8, 35), (9, 40), (10, 45)]
    cursor.executemany('INSERT INTO discounts (t_shirt_id, pct_discount) VALUES (?, ?)', discounts)

    conn.commit()
    conn.close()
    print("SQLite database 'atliq_tshirts.db' created and populated!")

init_sqlite_db()