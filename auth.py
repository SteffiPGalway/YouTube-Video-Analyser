import sqlite3
import hashlib
import os

DB_PATH = os.path.join(os.path.dirname(__file__), ".streamlit", "users.db")

DB_NAME = "users.db"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            subscription_type TEXT DEFAULT 'free', -- 'free' or 'paid'
            is_admin INTEGER DEFAULT 0              -- 0 = user, 1 = admin
        )
    """)
    conn.commit()
    conn.close()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(email: str, password: str) -> bool:
    """Register a new user (default: free tier, non-admin)."""
    init_db()
    conn = get_connection()
    c = conn.cursor()
    try:
        password_hash = hash_password(password)
        c.execute(
            "INSERT INTO users (email, password_hash, subscription_type, is_admin) VALUES (?, ?, ?, ?)",
            (email, password_hash, "free", 0)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # email already exists
        return False
    finally:
        conn.close()

def login_user(email: str, password: str) -> bool:
    """Check credentials."""
    init_db()
    conn = get_connection()
    c = conn.cursor()
    password_hash = hash_password(password)
    c.execute("SELECT * FROM users WHERE email = ? AND password_hash = ?", (email, password_hash))
    user = c.fetchone()
    conn.close()
    return user is not None

def get_user_by_email(email: str):
    """Return full user record as dict, or None if not found."""
    init_db()
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, email, subscription_type, is_admin FROM users WHERE email = ?", (email,))
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "id": row[0],
        "email": row[1],
        "subscription_type": row[2],
        "is_admin": bool(row[3])
    }

def set_user_subscription(email: str, subscription_type: str):
    """Update user subscription type (free/paid)."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE users SET subscription_type = ? WHERE email = ?", (subscription_type, email))
    conn.commit()
    conn.close()

def make_admin(email: str):
    """Grant admin rights to a user."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE users SET is_admin = 1 WHERE email = ?", (email,))
    conn.commit()
    conn.close()
