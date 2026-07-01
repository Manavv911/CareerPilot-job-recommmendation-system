"""
init_db.py
Creates the database tables and seeds initial data (jobs + an admin user).
Run this ONCE before starting the app:

    python init_db.py
"""

import json
import os
import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash

from config import DATABASE, ADMIN_EMAIL, ADMIN_PASSWORD

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    skills TEXT DEFAULT '',
    experience TEXT DEFAULT '',
    education TEXT DEFAULT '',
    location TEXT DEFAULT '',
    preferred_category TEXT DEFAULT '',
    is_admin INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    description TEXT NOT NULL,
    required_skills TEXT DEFAULT '',
    location TEXT DEFAULT '',
    category TEXT DEFAULT '',
    salary TEXT DEFAULT '',
    posted_date TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    job_id INTEGER NOT NULL,
    status TEXT DEFAULT 'Applied',
    applied_date TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (job_id) REFERENCES jobs(id),
    UNIQUE (user_id, job_id)
);

CREATE TABLE IF NOT EXISTS saved_jobs (
    user_id INTEGER NOT NULL,
    job_id INTEGER NOT NULL,
    PRIMARY KEY (user_id, job_id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (job_id) REFERENCES jobs(id)
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    message TEXT NOT NULL,
    is_read INTEGER DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);
"""


def main():
    # Delete existing DB so re-running gives a clean, fresh state.
    if os.path.exists(DATABASE):
        os.remove(DATABASE)
        print(f"[ok] Removed existing database: {DATABASE}")

    conn = sqlite3.connect(DATABASE)
    conn.executescript(SCHEMA)
    print("[ok] Created tables: users, jobs, applications, saved_jobs")

    # ---- Seed admin user ----
    conn.execute(
        "INSERT INTO users (name, email, password_hash, is_admin) VALUES (?, ?, ?, 1)",
        ("Administrator", ADMIN_EMAIL, generate_password_hash(ADMIN_PASSWORD)),
    )
    print(f"[ok] Seeded admin user -> {ADMIN_EMAIL} / {ADMIN_PASSWORD}")

    # ---- Seed a demo job-seeker for quick testing ----
    conn.execute(
        "INSERT INTO users (name, email, password_hash, skills, experience, education, location, preferred_category, is_admin) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)",
        (
            "Demo User",
            "demo@jobportal.com",
            generate_password_hash("demo123"),
            "Python, Machine Learning, SQL, Pandas, scikit-learn",
            "1 year internship in data analysis",
            "B.Tech in Computer Science",
            "Bangalore",
            "Machine Learning",
        ),
    )
    print("[ok] Seeded demo user -> demo@jobportal.com / demo123")

    # ---- Seed jobs from JSON file ----
    seed_path = os.path.join(os.path.dirname(__file__), "jobs_seed.json")
    with open(seed_path, "r", encoding="utf-8") as f:
        jobs = json.load(f)

    for job in jobs:
        conn.execute(
            """INSERT INTO jobs
               (title, company, description, required_skills, location, category, salary)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                job["title"],
                job["company"],
                job["description"],
                job["required_skills"],
                job["location"],
                job["category"],
                job["salary"],
            ),
        )
    print(f"[ok] Seeded {len(jobs)} jobs from jobs_seed.json")

    conn.commit()
    conn.close()
    print("\nDatabase initialization complete! You can now run:  python app.py")


if __name__ == "__main__":
    main()
