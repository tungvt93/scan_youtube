import sqlite3
import os

DB_PATH = r"d:\TIKTOK\Scan_video\youtube_data.db"

def migrate():
    if not os.path.exists(DB_PATH):
        print("Database not found.")
        return
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute("ALTER TABLE channels ADD COLUMN avg_upload_interval_hours FLOAT;")
        print("Successfully added avg_upload_interval_hours to channels table.")
    except sqlite3.OperationalError as e:
        print(f"Migration error or already migrated: {e}")
        
    conn.commit()
    conn.close()

if __name__ == "__main__":
    migrate()
