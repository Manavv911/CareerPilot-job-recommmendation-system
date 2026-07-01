"""
config.py
Central configuration for the Job Recommendation Platform.
Keeps settings in one place so other files can import them easily.
"""

import os

# Base directory of the project (the folder this file lives in)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# SQLite database file path. The DB is just a single file in the project folder.
DATABASE = os.path.join(BASE_DIR, "jobportal.db")

# Secret key used by Flask to sign session cookies & flash messages.
# In a real deployment you should keep this private and load it from an environment variable.
SECRET_KEY = os.environ.get("SECRET_KEY", "college-project-secret-key-change-in-production")

# Folder where HTML templates (Jinja2) live
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

# Folder for static files (CSS, JS, images)
STATIC_DIR = os.path.join(BASE_DIR, "static")

# Default admin credentials created by init_db.py
ADMIN_EMAIL = "admin@jobportal.com"
ADMIN_PASSWORD = "admin123"
