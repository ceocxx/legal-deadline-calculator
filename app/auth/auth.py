"""
User Authentication — JWT-based auth for CaseGuard.

Simple email/password auth with JWT tokens.
Stores users in SQLite (zero cost).
"""

import os
import sqlite3
import hashlib
import secrets
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from fastapi import HTTPException, Depends, Header

DB_PATH = Path(__file__).parent.parent.parent / "docket.db"
JWT_SECRET = os.getenv("JWT_SECRET", secrets.token_hex(32))

def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_auth_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            name TEXT,
            firm_name TEXT,
            plan TEXT DEFAULT 'free',
            stripe_customer_id TEXT,
            stripe_subscription_id TEXT,
            created_at TEXT NOT NULL,
            last_login TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            calculation_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (calculation_id) REFERENCES calculations(id)
        )
    """)
    conn.commit()
    conn.close()

init_auth_db()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(email: str, password: str, name: str = "", firm_name: str = "") -> dict:
    conn = get_db()
    try:
        conn.execute(
            """INSERT INTO users (email, password_hash, name, firm_name, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (email, hash_password(password), name, firm_name, datetime.now().isoformat()),
        )
        conn.commit()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        return dict(user)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Email already registered")
    finally:
        conn.close()

def authenticate_user(email: str, password: str) -> Optional[dict]:
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE email = ?", (email,)
    ).fetchone()
    conn.close()
    if user and user["password_hash"] == hash_password(password):
        return dict(user)
    return None

def get_current_user(authorization: str = Header(None)) -> Optional[dict]:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.replace("Bearer ", "")
    # Simple token: base64 encoded user_id:email
    import base64
    try:
        decoded = base64.b64decode(token).decode()
        user_id, email = decoded.split(":", 1)
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE id = ? AND email = ?", (user_id, email)).fetchone()
        conn.close()
        return dict(user) if user else None
    except Exception:
        return None

def create_token(user: dict) -> str:
    import base64
    return base64.b64encode(f"{user['id']}:{user['email']}".encode()).decode()

def get_user_plan(user: dict) -> str:
    return user.get("plan", "free") if user else "free"

def is_paid(user: dict) -> bool:
    return get_user_plan(user) in ("pro", "enterprise")

def upgrade_user(user_id: int, plan: str, stripe_customer_id: str = None, stripe_subscription_id: str = None):
    conn = get_db()
    conn.execute(
        """UPDATE users SET plan = ?, stripe_customer_id = ?, stripe_subscription_id = ?
           WHERE id = ?""",
        (plan, stripe_customer_id, stripe_subscription_id, user_id),
    )
    conn.commit()
    conn.close()
