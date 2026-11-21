import os
import sqlite3
import logging

logger = logging.getLogger(__name__)

env_path = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(env_path):
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1)
                os.environ.setdefault(k.strip(), v.strip())

DB_TYPE = os.environ.get('DB_TYPE', 'sqlite').lower()

class Row:
    def __init__(self, data_dict, columns):
        self._dict = data_dict
        self._columns = columns
        self._values = [data_dict[col] for col in columns]

    def __getitem__(self, item):
        if isinstance(item, int):
            return self._values[item]
        return self._dict[item]

    def __iter__(self):
        return iter(self._values)

    def __len__(self):
        return len(self._values)

    def keys(self):
        return self._columns

    def values(self):
        return self._values

    def items(self):
        return self._dict.items()

    def get(self, key, default=None):
        return self._dict.get(key, default)

    def __repr__(self):
        return f"Row({self._dict})"

class MySQLCursorAdapter:
    def __init__(self, cursor):
        self._cursor = cursor
        self.lastrowid = None

    def _convert_query(self, query):
        if not query:
            return query
        # Replace ? with %s for MySQL connector
        return query.replace('?', '%s')

    def execute(self, query, params=None):
        query = self._convert_query(query)
        if params is not None:
            self._cursor.execute(query, params)
        else:
            self._cursor.execute(query)
        self.lastrowid = self._cursor.lastrowid
        return self

    def fetchone(self):
        r = self._cursor.fetchone()
        if r is None:
            return None
        if self._cursor.description:
            cols = [col[0] for col in self._cursor.description]
            return Row(r, cols)
        return r

    def fetchall(self):
        rows = self._cursor.fetchall()
        if not rows:
            return []
        if self._cursor.description:
            cols = [col[0] for col in self._cursor.description]
            return [Row(r, cols) for r in rows]
        return rows

class MySQLConnectionAdapter:
    def __init__(self, connection):
        self._conn = connection

    def cursor(self):
        return MySQLCursorAdapter(self._conn.cursor(dictionary=True))

    def execute(self, query, params=None):
        cur = self.cursor()
        cur.execute(query, params)
        return cur

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()

def get_db_connection():
    if DB_TYPE == 'mysql':
        import mysql.connector
        from urllib.parse import urlparse

        db_url = os.environ.get('MYSQL_URL') or os.environ.get('DATABASE_URL')
        if db_url and db_url.startswith('mysql'):
            parsed = urlparse(db_url)
            host = parsed.hostname
            port = parsed.port or 3306
            user = parsed.username
            password = parsed.password or ''
            database_name = parsed.path.lstrip('/')
        else:
            host = os.environ.get('MYSQL_HOST', 'localhost')
            port = int(os.environ.get('MYSQL_PORT', 3306))
            user = os.environ.get('MYSQL_USER', 'root')
            password = os.environ.get('MYSQL_PASSWORD', '')
            database_name = os.environ.get('MYSQL_DB', 'car_parking_db')

        conn = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database_name,
            autocommit=True
        )

        return MySQLConnectionAdapter(conn)
    else:
        conn = sqlite3.connect('parking_app.db')
        conn.row_factory = sqlite3.Row
        return conn

def get_booking_by_id(booking_id):
    conn = get_db_connection()
    booking = conn.execute('SELECT * FROM parking_bookings WHERE id = ?', (booking_id,)).fetchone()
    if DB_TYPE != 'mysql' and hasattr(conn, 'close'):
        conn.close()
    return booking

def insert_user(email, username, password, fullname, address, pincode):
    """Insert a new user. Returns (True, None) on success, (False, error_msg) on failure."""
    conn = get_db_connection()
    try:
        conn.execute(
            'INSERT INTO users (email, username, password, fullname, address, pincode) VALUES (?, ?, ?, ?, ?, ?)',
            (email, username, password, fullname, address, pincode)
        )
        conn.commit()
        return True, None
    except Exception as e:
        err = str(e)
        logger.error(f"insert_user error: {err}")
        if 'Duplicate entry' in err or 'UNIQUE constraint' in err:
            return False, 'username_taken'
        return False, err
    finally:
        if hasattr(conn, 'close'):
            conn.close()

def update_user(user_id, fullname, address, pincode, email):
    """Update existing user's profile fields."""
    conn = get_db_connection()
    try:
        conn.execute(
            'UPDATE users SET fullname = ?, address = ?, pincode = ?, email = ? WHERE id = ?',
            (fullname, address, pincode, email, user_id)
        )
        conn.commit()
        return True, None
    except Exception as e:
        logger.error(f"update_user error: {e}")
        return False, str(e)
    finally:
        if hasattr(conn, 'close'):
            conn.close()

def insert_parking_lot(location_name, address, pincode, price_per_hour, max_spots):
    """Insert a new parking lot and create its slots."""
    conn = get_db_connection()
    try:
        conn.execute(
            'INSERT INTO parking_lots (location_name, address, pincode, price_per_hour, max_spots) VALUES (?, ?, ?, ?, ?)',
            (location_name, address, pincode, price_per_hour, max_spots)
        )
        # Get the new lot's ID
        lot_id = conn.execute('SELECT id FROM parking_lots WHERE location_name = ? ORDER BY id DESC LIMIT 1',
                              (location_name,)).fetchone()['id']
        # Create all slots as available
        for slot_num in range(1, max_spots + 1):
            conn.execute(
                'INSERT INTO parking_slots (parking_lot_id, slot_number, status) VALUES (?, ?, ?)',
                (lot_id, slot_num, 'available')
            )
        conn.commit()
        return True, None
    except Exception as e:
        logger.error(f"insert_parking_lot error: {e}")
        return False, str(e)
    finally:
        if hasattr(conn, 'close'):
            conn.close()

def reassign_slot_numbers(conn, lot_id):
    """Reassign slot_number sequentially (1..N) for a given parking_lot_id."""
    cur = conn.cursor()
    cur.execute('SELECT id FROM parking_slots WHERE parking_lot_id = ? ORDER BY id ASC', (lot_id,))
    slots = cur.fetchall()
    for idx, slot in enumerate(slots, start=1):
        cur.execute('UPDATE parking_slots SET slot_number = ? WHERE id = ?', (idx, slot['id']))
    conn.commit()



































