# database.py
# SQLite version — no MySQL needed

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "babybreath.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn   = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp        DATETIME DEFAULT CURRENT_TIMESTAMP,
            temperature      REAL,
            humidity         REAL,
            air_quality      INTEGER,
            motion_detected  INTEGER,
            vibration_detected INTEGER,
            health_score     INTEGER,
            alert_level      INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alert_log (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp   DATETIME DEFAULT CURRENT_TIMESTAMP,
            alert_level INTEGER,
            message     TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT UNIQUE NOT NULL,
            password   TEXT NOT NULL,
            role       TEXT DEFAULT 'parent',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS baby_profile (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT,
            birthdate  TEXT,
            weight     REAL,
            gender     TEXT,
            notes      TEXT,
            photo      TEXT,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS emergency_contacts (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT,
            phone     TEXT,
            email     TEXT,
            relation  TEXT
        )
    """)

    # Create default admin if not exists
    cursor.execute("SELECT * FROM users WHERE username='admin'")
    if not cursor.fetchone():
        import hashlib
        pw = hashlib.sha256("admin123".encode()).hexdigest()
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", pw, "admin")
        )

    conn.commit()
    conn.close()
    print("  [DB] Database initialized successfully")


def save_reading(data):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO readings
            (temperature, humidity, air_quality, motion_detected,
             vibration_detected, health_score, alert_level)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get("temperature"),
            data.get("humidity"),
            data.get("air_quality"),
            1 if data.get("motion")     else 0,
            1 if data.get("vibration")  else 0,
            data.get("health_score"),
            data.get("alert_level")
        ))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"  [DB] Error saving reading: {e}")


def save_alert(level, message):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO alert_log (alert_level, message) VALUES (?, ?)",
            (level, message)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"  [DB] Error saving alert: {e}")


def get_latest_readings(limit=20):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM readings
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        print(f"  [DB] Error getting readings: {e}")
        return []


def get_all_alerts(limit=50):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM alert_log
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        print(f"  [DB] Error getting alerts: {e}")
        return []


def get_readings_by_period(days=1):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM readings
            WHERE timestamp >= datetime('now', ?)
            ORDER BY timestamp ASC
        """, (f"-{days} days",))
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        print(f"  [DB] Error getting readings by period: {e}")
        return []


def get_alerts_by_period(days=1):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM alert_log
            WHERE timestamp >= datetime('now', ?)
            ORDER BY timestamp ASC
        """, (f"-{days} days",))
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        print(f"  [DB] Error getting alerts by period: {e}")
        return []


def get_all_users():
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        print(f"  [DB] Error getting users: {e}")
        return []


def add_user(username, password, role="parent"):
    try:
        import hashlib
        pw     = hashlib.sha256(password.encode()).hexdigest()
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (username, pw, role)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"  [DB] Error adding user: {e}")
        return False


def delete_user(user_id):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE id=?", (user_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"  [DB] Error deleting user: {e}")


def get_baby_profile():
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM baby_profile LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    except Exception as e:
        print(f"  [DB] Error getting baby profile: {e}")
        return None


def save_baby_profile(name, birthdate, weight, gender, notes, photo=None):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM baby_profile LIMIT 1")
        existing = cursor.fetchone()
        if existing:
            if photo:
                cursor.execute("""
                    UPDATE baby_profile
                    SET name=?, birthdate=?, weight=?, gender=?, notes=?, photo=?,
                        updated_at=datetime('now')
                    WHERE id=?
                """, (name, birthdate, weight, gender, notes, photo, existing[0]))
            else:
                cursor.execute("""
                    UPDATE baby_profile
                    SET name=?, birthdate=?, weight=?, gender=?, notes=?,
                        updated_at=datetime('now')
                    WHERE id=?
                """, (name, birthdate, weight, gender, notes, existing[0]))
        else:
            cursor.execute("""
                INSERT INTO baby_profile (name, birthdate, weight, gender, notes, photo)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, birthdate, weight, gender, notes, photo))
        conn.commit()
        conn.close()
        print("  [DB] Baby profile saved")
    except Exception as e:
        print(f"  [DB] Error saving baby profile: {e}")


def get_all_contacts():
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM emergency_contacts")
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        print(f"  [DB] Error getting contacts: {e}")
        return []


def add_contact(name, phone, email, relation):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO emergency_contacts (name, phone, email, relation) VALUES (?, ?, ?, ?)",
            (name, phone, email, relation)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"  [DB] Error adding contact: {e}")


def delete_contact(contact_id):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM emergency_contacts WHERE id=?", (contact_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"  [DB] Error deleting contact: {e}")


def update_contact(contact_id, name, phone, email, relation):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE emergency_contacts
            SET name=?, phone=?, email=?, relation=?
            WHERE id=?
        """, (name, phone, email, relation, contact_id))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"  [DB] Error updating contact: {e}")


def verify_login(username, password):
    try:
        import hashlib
        pw     = hashlib.sha256(password.encode()).hexdigest()
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, pw)
        )
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    except Exception as e:
        print(f"  [DB] Error verifying login: {e}")
        return None