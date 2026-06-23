# auth.py
# Handles user authentication — SQLite version

from flask_login import LoginManager, UserMixin
import hashlib
from modules.database import get_connection

login_manager = LoginManager()

class User(UserMixin):
    def __init__(self, id, username, role):
        self.id       = id
        self.username = username
        self.role     = role

@login_manager.user_loader
def load_user(user_id):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return User(row["id"], row["username"], row["role"])
    except:
        return None

def verify_login(username, password):
    """Check username and password, return User if correct"""
    try:
        pw     = hashlib.sha256(password.encode()).hexdigest()
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, pw)
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            return User(row["id"], row["username"], row["role"])
    except:
        return None

def create_default_admin():
    """Creates admin account if no users exist"""
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        count = cursor.fetchone()[0]
        if count == 0:
            pw = hashlib.sha256("admin123".encode()).hexdigest()
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                ("admin", pw, "admin")
            )
            conn.commit()
            print("  [AUTH] Default admin created — username: admin, password: admin123")
        conn.close()
    except Exception as e:
        print(f"  [AUTH] Error: {e}")