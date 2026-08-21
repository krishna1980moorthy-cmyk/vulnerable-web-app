import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = 'database.db'

def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    print("Initializing database...")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Create tables
    c.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            username TEXT UNIQUE, 
            password TEXT, 
            email TEXT, 
            profile_info TEXT
        )
    ''')
    
    c.execute('''
        CREATE TABLE comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            username TEXT, 
            comment TEXT
        )
    ''')

    # Insert dummy users for the lab
    # INTENTIONALLY VULNERABLE: Passwords stored as plaintext
    c.execute("INSERT INTO users (username, password, email, profile_info) VALUES ('admin', 'admin123', 'admin@local.test', 'Administrator super secret profile data.')")
    c.execute("INSERT INTO users (username, password, email, profile_info) VALUES ('alice', 'password', 'alice@local.test', 'Alice loves cryptography.')")
    c.execute("INSERT INTO users (username, password, email, profile_info) VALUES ('bob', 'qwerty', 'bob@local.test', 'Bob is learning web development.')")

    # Insert a dummy comment
    c.execute("INSERT INTO comments (username, comment) VALUES ('admin', 'Welcome to the vulnerable lab! Please keep all testing local.')")

    conn.commit()
    conn.close()
    print("Database initialized successfully with dummy data.")

if __name__ == '__main__':
    init_db()
