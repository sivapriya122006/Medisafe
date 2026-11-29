import sqlite3
from flask import g
import os

DATABASE = os.path.join(os.path.dirname(__file__), "medisafe.db")

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            age INTEGER DEFAULT 60,
            role TEXT DEFAULT 'patient',
            lang TEXT DEFAULT 'en',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            dosage TEXT NOT NULL,
            frequency TEXT NOT NULL,
            time_slot TEXT NOT NULL,
            start_date TEXT,
            end_date TEXT,
            notes TEXT,
            severity_score REAL DEFAULT 5,
            active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS medicine_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            medicine_id INTEGER NOT NULL,
            log_date TEXT NOT NULL,
            status TEXT NOT NULL,
            logged_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (medicine_id) REFERENCES medicines(id)
        );

        CREATE TABLE IF NOT EXISTS interaction_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            med1_name TEXT NOT NULL,
            med2_name TEXT NOT NULL,
            result TEXT NOT NULL,
            score REAL,
            explanation TEXT,
            checked_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        INSERT OR IGNORE INTO users (name, email, password, age, role, lang)
        VALUES ('Demo Patient', 'demo@medisafe.com', 'demo123', 68, 'patient', 'en');
    """)
    db.commit()

    # Seed demo medicines
    user = db.execute("SELECT id FROM users WHERE email='demo@medisafe.com'").fetchone()
    if user:
        count = db.execute("SELECT COUNT(*) as c FROM medicines WHERE user_id=?", (user["id"],)).fetchone()["c"]
        if count == 0:
            demo_meds = [
                (user["id"], "Metformin", "500mg", "Twice daily", "morning", 6),
                (user["id"], "Amlodipine", "5mg", "Once daily", "morning", 5),
                (user["id"], "Aspirin", "75mg", "Once daily", "night", 7),
                (user["id"], "Atorvastatin", "10mg", "Once daily", "night", 6),
                (user["id"], "Warfarin", "2mg", "Once daily", "night", 9),
            ]
            db.executemany(
                "INSERT INTO medicines (user_id,name,dosage,frequency,time_slot,severity_score) VALUES (?,?,?,?,?,?)",
                demo_meds
            )
            db.commit()
