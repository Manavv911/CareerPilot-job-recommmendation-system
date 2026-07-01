import models
import os
if os.path.exists("test_db.sqlite"):
    os.remove("test_db.sqlite")

# Temporarily override DATABASE path in models if possible
models.DATABASE = "test_db.sqlite"

print("Testing initialization...")
models.initialize_database()

print("Creating user...")
user_id = models.create_user("Test User", "test@example.com", "password")

print("Creating job...")
job_id = models.create_job("Software Engineer", "Tech Inc", "A great job", "Python, SQL", "Remote", "Engineering", "$100k")

print("Applying to job...")
models.apply_to_job(user_id, job_id)

print("Deleting job...")
try:
    models.delete_job(job_id)
    print("Job deleted successfully.")
except Exception as e:
    print(f"Failed to delete job: {e}")
