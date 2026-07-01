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
"""

import sqlite3
from werkzeug.security import generate_password_hash
from config import DATABASE


def get_db():
    """Open a new SQLite connection. Row objects behave like dicts (row['col'])."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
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
