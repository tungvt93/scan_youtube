import sqlite3
import os

db_path = 'youtube_data.db'

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE videos ADD COLUMN region VARCHAR")
        conn.commit()
        print("Successfully added 'region' column to 'videos' table.")
    except sqlite3.OperationalError as e:
        print(f"Error (maybe column already exists): {e}")
    conn.close()
else:
    print("Database file not found.")
