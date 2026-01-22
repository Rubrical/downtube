import sqlite3
import datetime
import os

class DatabaseManager:
    def __init__(self, db_name="downloads.db"):
        self.db_name = db_name
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS downloads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                url TEXT,
                output_path TEXT,
                format_note TEXT,
                status TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

    def add_download(self, title, url, output_path, format_note, status="Completed"):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO downloads (title, url, output_path, format_note, status)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, url, output_path, format_note, status))
        conn.commit()
        conn.close()

    def get_history(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        # Newer first
        cursor.execute('SELECT title, url, output_path, format_note, timestamp, status FROM downloads ORDER BY timestamp DESC')
        rows = cursor.fetchall()
        conn.close()
        return rows
