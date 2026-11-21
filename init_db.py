"""
Database Initialization Script for MySQL/SQLite.
Run this script to initialize or seed the database schema automatically.
Usage:
    python init_db.py
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

DB_TYPE = os.environ.get('DB_TYPE', 'mysql').lower()

def init_mysql():
    import mysql.connector
    
    from urllib.parse import urlparse
    db_url = os.environ.get('MYSQL_URL') or os.environ.get('DATABASE_URL')
    if db_url and db_url.startswith('mysql'):
        parsed = urlparse(db_url)
        host = parsed.hostname
        port = parsed.port or 3306
        user = parsed.username
        password = parsed.password or ''
        dbname = parsed.path.lstrip('/')
    else:
        host = os.environ.get('MYSQL_HOST', 'localhost')
        port = int(os.environ.get('MYSQL_PORT', 3306))
        user = os.environ.get('MYSQL_USER', 'root')
        password = os.environ.get('MYSQL_PASSWORD', '')
        dbname = os.environ.get('MYSQL_DB', 'car_parking_db')
    
    print(f"Connecting to MySQL server at {host}:{port} for database '{dbname}'...")
    
    # 1. Connect to database directly, or create if not present
    try:
        conn = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=dbname
        )
        cursor = conn.cursor()
        print(f"Connected to database '{dbname}'.")
    except Exception as e:
        print(f"Direct connection failed ({e}), attempting to create database...")
        conn = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {dbname} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        cursor.execute(f"USE {dbname};")
        print(f"Database '{dbname}' selected/created.")
    
    # 2. Read and execute schema_mysql.sql
    schema_path = os.path.join(os.path.dirname(__file__), 'schema_mysql.sql')
    if not os.path.exists(schema_path):
        print(f"Error: Schema file not found at {schema_path}")
        sys.exit(1)
        
    with open(schema_path, 'r', encoding='utf-8') as f:
        sql_commands = f.read()
        
    # Split by semicolon statements
    statements = [stmt.strip() for stmt in sql_commands.split(';') if stmt.strip()]
    
    for statement in statements:
        # Skip pure comment lines
        lines = [line for line in statement.splitlines() if not line.strip().startswith('--')]
        clean_statement = '\n'.join(lines).strip()
        if clean_statement:
            try:
                cursor.execute(clean_statement)
            except Exception as e:
                print(f"Warning/Error executing statement: {e}")
                
    conn.commit()

    # 3. Seed slots for any lot that doesn't have slots yet
    cursor.execute("SELECT id, max_spots FROM parking_lots")
    lots = cursor.fetchall()
    for lot_id, max_spots in lots:
        cursor.execute("SELECT COUNT(*) FROM parking_slots WHERE parking_lot_id = %s", (lot_id,))
        count = cursor.fetchone()[0]
        if count == 0:
            for s in range(1, max_spots + 1):
                cursor.execute(
                    "INSERT INTO parking_slots (parking_lot_id, slot_number, status) VALUES (%s, %s, 'available')",
                    (lot_id, s)
                )
    conn.commit()
    cursor.close()
    conn.close()
    print("MySQL Database initialized and seeded successfully!")

if __name__ == '__main__':
    print(f"Initializing database (DB_TYPE={DB_TYPE})...")
    if DB_TYPE == 'mysql':
        init_mysql()
    else:
        print("DB_TYPE is sqlite. SQLite initializes automatically upon application start.")






















