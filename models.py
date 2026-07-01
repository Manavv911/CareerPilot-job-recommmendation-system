"""
models.py
Database access layer for the Job Recommendation Platform.

We use plain SQLite3 (no ORM) so the code is easy to read for beginners.
Each function opens a connection, runs a query, and returns Python dicts/lists.

Tables:
    users         - job seekers + admin
    jobs          - job postings
    applications  - which user applied to which job
    saved_jobs    - which user saved (bookmarked) which job
    notifications - smart alerts for users
"""

import sqlite3
from werkzeug.security import generate_password_hash
from config import DATABASE


SCHEMA_STATEMENTS = [
    """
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
    )
    """,
    """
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
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        job_id INTEGER NOT NULL,
        status TEXT DEFAULT 'Applied',
        applied_date TEXT DEFAULT (datetime('now','localtime')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
        UNIQUE (user_id, job_id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS saved_jobs (
        user_id INTEGER NOT NULL,
        job_id INTEGER NOT NULL,
        PRIMARY KEY (user_id, job_id),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        message TEXT NOT NULL,
        is_read INTEGER DEFAULT 0,
        created_at TEXT DEFAULT (datetime('now','localtime')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """,
]


def initialize_database(conn=None):
    """Create required tables if the database is empty or brand new."""
    if conn is None:
        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        should_close = True
    else:
        should_close = False

    conn.execute("PRAGMA foreign_keys = ON")
    for statement in SCHEMA_STATEMENTS:
        conn.execute(statement)
    conn.commit()

    if should_close:
        conn.close()


def get_db():
    """Open a new SQLite connection. Row objects behave like dicts (row['col'])."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    initialize_database(conn)
    return conn


# ----------------------------------------------------------------------------
# USERS
# ----------------------------------------------------------------------------
def create_user(name, email, password, is_admin=False):
    """Insert a new user. Password is hashed before storage."""
    conn = get_db()
    password_hash = generate_password_hash(password)
    cur = conn.execute(
        "INSERT INTO users (name, email, password_hash, is_admin) VALUES (?, ?, ?, ?)",
        (name, email, password_hash, 1 if is_admin else 0),
    )
    conn.commit()
    user_id = cur.lastrowid
    conn.close()
    return user_id


def get_user_by_email(email):
    conn = get_db()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return row


def get_user_by_id(user_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return row

def get_all_users(include_admins=False):
    conn = get_db()
    if include_admins:
        rows = conn.execute("SELECT * FROM users").fetchall()
    else:
        rows = conn.execute("SELECT * FROM users WHERE is_admin = 0").fetchall()
    conn.close()
    return rows

def update_user_profile(user_id, skills, experience, education, location, preferred_category):
    """Save the job-seeker profile fields used by the recommendation engine."""
    conn = get_db()
    conn.execute(
        """UPDATE users
           SET skills = ?, experience = ?, education = ?, location = ?,
               preferred_category = ?
           WHERE id = ?""",
        (skills, experience, education, location, preferred_category, user_id),
    )
    conn.commit()
    conn.close()


# ----------------------------------------------------------------------------
# JOBS
# ----------------------------------------------------------------------------
def get_all_jobs():
    conn = get_db()
    rows = conn.execute("SELECT * FROM jobs ORDER BY posted_date DESC").fetchall()
    conn.close()
    return rows


def get_job_by_id(job_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    conn.close()
    return row


def search_jobs(keyword, location, category):
    """Search jobs by keyword (title/description/skills), location, and category."""
    conn = get_db()
    query = (
        "SELECT * FROM jobs WHERE 1=1 "
        "AND (title LIKE ? OR description LIKE ? OR required_skills LIKE ?) "
        "AND location LIKE ? "
        "AND category LIKE ? "
        "ORDER BY posted_date DESC"
    )
    kw = f"%{keyword}%" if keyword else "%"
    loc = f"%{location}%" if location else "%"
    cat = f"%{category}%" if category else "%"
    rows = conn.execute(query, (kw, kw, kw, loc, cat)).fetchall()
    conn.close()
    return rows


def create_job(title, company, description, required_skills, location, category, salary):
    conn = get_db()
    cur = conn.execute(
        """INSERT INTO jobs
           (title, company, description, required_skills, location, category, salary)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (title, company, description, required_skills, location, category, salary),
    )
    conn.commit()
    job_id = cur.lastrowid
    conn.close()
    return job_id


def delete_job(job_id):
    conn = get_db()
    conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
    conn.commit()
    conn.close()


# ----------------------------------------------------------------------------
# APPLICATIONS
# ----------------------------------------------------------------------------
def apply_to_job(user_id, job_id):
    """Insert an application only if the user hasn't already applied."""
    conn = get_db()
    existing = conn.execute(
        "SELECT id FROM applications WHERE user_id = ? AND job_id = ?",
        (user_id, job_id),
    ).fetchone()
    if existing:
        conn.close()
        return False
    conn.execute(
        "INSERT INTO applications (user_id, job_id, status) VALUES (?, ?, ?)",
        (user_id, job_id, "Applied"),
    )
    conn.commit()
    conn.close()
    return True


def get_user_applications(user_id):
    """Return all jobs a user has applied to, with application status."""
    conn = get_db()
    rows = conn.execute(
        """SELECT a.id AS application_id, a.status, a.applied_date,
                  j.id AS job_id, j.title, j.company, j.location
           FROM applications a
           JOIN jobs j ON a.job_id = j.id
           WHERE a.user_id = ?
           ORDER BY a.applied_date DESC""",
        (user_id,),
    ).fetchall()
    conn.close()
    return rows


def get_job_applicants(job_id):
    conn = get_db()
    rows = conn.execute(
        """SELECT a.id AS application_id, a.status, a.applied_date,
                  u.id AS user_id, u.name, u.email, u.skills, u.experience
           FROM applications a
           JOIN users u ON a.user_id = u.id
           WHERE a.job_id = ?
           ORDER BY a.applied_date DESC""",
        (job_id,),
    ).fetchall()
    conn.close()
    return rows


def update_application_status(application_id, status):
    conn = get_db()
    conn.execute(
        "UPDATE applications SET status = ? WHERE id = ?", (status, application_id)
    )
    conn.commit()
    conn.close()


# ----------------------------------------------------------------------------
# SAVED JOBS (bookmarks)
# ----------------------------------------------------------------------------
def toggle_saved_job(user_id, job_id):
    """Bookmark a job if not saved, otherwise remove it. Returns True if now saved."""
    conn = get_db()
    existing = conn.execute(
        "SELECT user_id FROM saved_jobs WHERE user_id = ? AND job_id = ?",
        (user_id, job_id),
    ).fetchone()
    if existing:
        conn.execute("DELETE FROM saved_jobs WHERE user_id = ? AND job_id = ?", (user_id, job_id))
        conn.commit()
        conn.close()
        return False
    else:
        conn.execute(
            "INSERT INTO saved_jobs (user_id, job_id) VALUES (?, ?)", (user_id, job_id)
        )
        conn.commit()
        conn.close()
        return True


def get_saved_job_ids(user_id):
    """Return a set of job_ids that the user has saved."""
    conn = get_db()
    rows = conn.execute(
        "SELECT job_id FROM saved_jobs WHERE user_id = ?", (user_id,)
    ).fetchall()
    conn.close()
    return {row["job_id"] for row in rows}


def get_saved_jobs(user_id):
    conn = get_db()
    rows = conn.execute(
        """SELECT j.* FROM saved_jobs s
           JOIN jobs j ON s.job_id = j.id
           WHERE s.user_id = ?
           ORDER BY j.posted_date DESC""",
        (user_id,),
    ).fetchall()
    conn.close()
    return rows


def is_job_saved(user_id, job_id):
    conn = get_db()
    row = conn.execute(
        "SELECT user_id FROM saved_jobs WHERE user_id = ? AND job_id = ?",
        (user_id, job_id),
    ).fetchone()
    conn.close()
    return row is not None


# ----------------------------------------------------------------------------
# NOTIFICATIONS
# ----------------------------------------------------------------------------
def create_notification(user_id, message):
    """Create a new smart alert for a user."""
    conn = get_db()
    conn.execute(
        "INSERT INTO notifications (user_id, message) VALUES (?, ?)",
        (user_id, message)
    )
    conn.commit()
    conn.close()

def get_user_notifications(user_id):
    """Get all notifications for a user."""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,)
    ).fetchall()
    conn.close()
    return rows

def mark_notifications_read(user_id):
    """Mark all notifications as read for a user."""
    conn = get_db()
    conn.execute(
        "UPDATE notifications SET is_read = 1 WHERE user_id = ?",
        (user_id,)
    )
    conn.commit()
    conn.close()

# ----------------------------------------------------------------------------
# ANALYTICS
# ----------------------------------------------------------------------------
def get_jobs_by_category_stats():
    """Returns the count of jobs per category for Chart.js"""
    conn = get_db()
    rows = conn.execute(
        "SELECT category, COUNT(*) as count FROM jobs GROUP BY category"
    ).fetchall()
    conn.close()
    return {row['category']: row['count'] for row in rows if row['category']}

def get_applications_by_status_stats():
    """Returns count of applications by status"""
    conn = get_db()
    rows = conn.execute(
        "SELECT status, COUNT(*) as count FROM applications GROUP BY status"
    ).fetchall()
    conn.close()
    return {row['status']: row['count'] for row in rows}

def get_candidate_skills_stats():
    """Returns the top 10 most popular skills among candidates."""
    conn = get_db()
    rows = conn.execute("SELECT skills FROM users WHERE is_admin = 0 AND skills != ''").fetchall()
    conn.close()
    
    skill_counts = {}
    for row in rows:
        if row['skills']:
            for skill in row['skills'].split(','):
                s = skill.strip().title()
                if s:
                    skill_counts[s] = skill_counts.get(s, 0) + 1
                    
    sorted_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    return {k: v for k, v in sorted_skills}

def get_employer_skills_stats():
    """Returns the top 10 most requested skills by employers."""
    conn = get_db()
    rows = conn.execute("SELECT required_skills FROM jobs WHERE required_skills != ''").fetchall()
    conn.close()
    
    skill_counts = {}
    for row in rows:
        if row['required_skills']:
            for skill in row['required_skills'].split(','):
                s = skill.strip().title()
                if s:
                    skill_counts[s] = skill_counts.get(s, 0) + 1
                    
    sorted_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    return {k: v for k, v in sorted_skills}
