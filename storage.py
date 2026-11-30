import sqlite3

class SQLiteStorage:
    def __init__(self, db_path='bot_orders.db'):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                user_id INTEGER PRIMARY KEY,
                pizza TEXT,
                size TEXT,
                drink TEXT
            )
        ''')
        self.conn.commit()

    def get_order(self, user_id):
        self.cursor.execute('SELECT pizza, size, drink FROM orders WHERE user_id = ?', (user_id,))
        row = self.cursor.fetchone()
        if row:
            return {'pizza': row[0], 'size': row[1], 'drink': row[2]}
        return {'pizza': None, 'size': None, 'drink': None}

    def update_order(self, user_id, **kwargs):
        self.cursor.execute('INSERT OR IGNORE INTO orders (user_id) VALUES (?)', (user_id,))
        for key, value in kwargs.items():
            if key in ['pizza', 'size', 'drink']:
                self.cursor.execute(f'UPDATE orders SET {key} = ? WHERE user_id = ?', (value, user_id))
        self.conn.commit()

    def clear_order(self, user_id):
        self.cursor.execute('DELETE FROM orders WHERE user_id = ?', (user_id,))
        self.conn.commit()