import os
import sqlite3
from app import app

def update_database_schema():
    """Update the database schema to add new columns"""
    
    # Get the database path from the app config
    db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
    
    # If it's a relative path, make it absolute
    if not os.path.isabs(db_path):
        db_path = os.path.join(os.getcwd(), db_path)
    
    print(f"Updating database at: {db_path}")
    
    # Connect to the database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if is_public column exists in file table
    cursor.execute("PRAGMA table_info(file)")
    columns = [column[1] for column in cursor.fetchall()]
    
    # Add is_public column if it doesn't exist
    if 'is_public' not in columns:
        print("Adding is_public column to file table...")
        cursor.execute("ALTER TABLE file ADD COLUMN is_public BOOLEAN DEFAULT 0")
    
    # Create file_share table if it doesn't exist
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS file_share (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        file_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        shared_by INTEGER NOT NULL,
        shared_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (file_id) REFERENCES file (id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES user (id) ON DELETE CASCADE,
        FOREIGN KEY (shared_by) REFERENCES user (id) ON DELETE CASCADE,
        UNIQUE (file_id, user_id)
    )
    """)
    
    # Commit changes and close connection
    conn.commit()
    conn.close()
    
    print("Database schema updated successfully!")

if __name__ == "__main__":
    with app.app_context():
        update_database_schema() 