"""
app.py
Main Flask application for the Job Recommendation Platform.

Run with:  python app.py
Then open: http://127.0.0.1:5000

Routes:
    /                       Home page
    /register, /login, /logout   Authentication
    /profile                Edit job-seeker profile
    /dashboard              ML-powered job recommendations (centerpiece)
    /jobs                   Browse & search all jobs
    /job/<id>               Job details + apply/save
    /applications           Track applied jobs
    /saved                  Saved (bookmarked) jobs
    /admin                  Admin dashboard (manage jobs, view applications)
    /admin/job/new          Post a new job
    /admin/job/<id>/delete  Delete a job
"""

import os
import secrets

from flask import (
    Flask, render_template, request, redirect, url_for, flash, session, abort
)
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()

import models
import recommendation
from config import SECRET_KEY, TEMPLATES_DIR, STATIC_DIR

try:
    import fitz  # PyMuPDF
    import spacy
    from google import genai
except ImportError:
    fitz = None
    spacy = None
    genai = None

app = Flask(__name__, template_folder=TEMPLATES_DIR, static_folder=STATIC_DIR)
app.secret_key = SECRET_KEY
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)
if os.environ.get("FLASK_ENV") == "production":
    app.config["SESSION_COOKIE_SECURE"] = True


@app.before_request
def ensure_csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    if request.method == "POST":
        token = request.form.get("csrf_token", "")
        if not token or token != session.get("csrf_token"):
            abort(400)


@app.context_processor
def global_context():
    user = current_user()
    if user:
        notifs = models.get_user_notifications(user["id"])
        unread = sum(1 for n in notifs if not n["is_read"])
        return {"notifications": notifs, "unread_notifications": unread, "csrf_token": session.get("csrf_token", "")}
    return {"notifications": [], "unread_notifications": 0, "csrf_token": session.get("csrf_token", "")}


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def current_user():
    """Return the logged-in user dict (or None) based on the session."""
    user_id = session.get("user_id")
    if user_id:
        return models.get_user_by_id(user_id)
    return None


def login_required(view):
    """Decorator: redirect to login page if the user is not logged in."""
    from functools import wraps

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            flash("Please log in to access that page.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    """Decorator: only allow admin users."""
    from functools import wraps

    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if not user or not user["is_admin"]:
            flash("Admin access only.", "danger")
            return redirect(url_for("index"))
        return view(*args, **kwargs)

    return wrapped


# ---------------------------------------------------------------------------
# Public routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    user = current_user()
    job_count = len(models.get_all_jobs())
    return render_template("index.html", user=user, job_count=job_count)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        if not name or not email or not password:
            flash("All fields are required.", "danger")
        elif password != confirm:
            flash("Passwords do not match.", "danger")
        elif models.get_user_by_email(email):
            flash("An account with that email already exists.", "danger")
        else:
            models.create_user(name, email, password)
            flash("Account created! Please complete your profile.", "success")
            # Log them in automatically
            user = models.get_user_by_email(email)
            session["user_id"] = user["id"]
            return redirect(url_for("profile"))
    return render_template("register.html", user=current_user())


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = models.get_user_by_email(email)
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            flash(f"Welcome back, {user['name']}!", "success")
            if user["is_admin"]:
                return redirect(url_for("admin_dashboard"))
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html", user=current_user())


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Profile
# ---------------------------------------------------------------------------
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = current_user()
    if request.method == "POST":
        skills = request.form.get("skills", "").strip()
        experience = request.form.get("experience", "").strip()
        education = request.form.get("education", "").strip()
        location = request.form.get("location", "").strip()
        preferred_category = request.form.get("preferred_category", "").strip()
        models.update_user_profile(
            user["id"], skills, experience, education, location, preferred_category
        )
        flash("Profile updated! Your recommendations will refresh.", "success")
        return redirect(url_for("dashboard"))
    return render_template("profile.html", user=user)

@app.route("/upload_resume", methods=["POST"])
@login_required
def upload_resume():
    if "resume" not in request.files:
        flash("No file uploaded.", "danger")
        return redirect(url_for("profile"))
    
    file = request.files["resume"]
    if file.filename == "":
        flash("No file selected.", "danger")
        return redirect(url_for("profile"))
    
    if not file.filename.lower().endswith(".pdf"):
        flash("Only PDF resumes are supported right now.", "danger")
        return redirect(url_for("profile"))

    if fitz is None or spacy is None:
        flash("Resume parsing dependencies are not installed in this environment.", "danger")
        return redirect(url_for("profile"))

    user = current_user()
    try:
        pdf_document = fitz.open(stream=file.read(), filetype="pdf")
        text = ""
        for page in pdf_document:
            text += page.get_text()
            
        nlp = spacy.load("en_core_web_sm")
        doc = nlp(text)
        
        skills = set()
        for chunk in doc.noun_chunks:
            if len(chunk.text) > 3 and len(chunk.text.split()) <= 2:
                skills.add(chunk.text.title())
        
        extracted_skills = ", ".join(list(skills)[:15])
        
        models.update_user_profile(
            user["id"], extracted_skills, user["experience"], user["education"], user["location"], user["preferred_category"]
        )
        flash("Resume parsed! We've extracted your core skills.", "success")
    except Exception as e:
        flash(f"Error parsing resume: Please ensure dependencies are installed.", "danger")
        
    return redirect(url_for("profile"))


# ---------------------------------------------------------------------------
# Dashboard - ML recommendations (centerpiece)
# ---------------------------------------------------------------------------
@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    jobs = models.get_all_jobs()
    saved_ids = models.get_saved_job_ids(user["id"])
    applied_ids = {a["job_id"] for a in models.get_user_applications(user["id"])}

    # Profile completion meter: show how much profile data the user has filled in.
    profile_fields = [
        bool((user["skills"] or "").strip()),
        bool((user["experience"] or "").strip()),
        bool((user["education"] or "").strip()),
        bool((user["location"] or "").strip()),
        bool((user["preferred_category"] or "").strip()),
    ]
    completed_fields = sum(profile_fields)
    total_fields = len(profile_fields)
    profile_completion = int((completed_fields / total_fields) * 100)
    has_profile = completed_fields > 0

    recommendations = []
    if has_profile:
        recommendations = recommendation.recommend_jobs(user, jobs, top_n=8)

    return render_template(
        "dashboard.html",
        user=user,
        recommendations=recommendations,
        saved_ids=saved_ids,
        applied_ids=applied_ids,
        has_profile=has_profile,
        profile_completion=profile_completion,
        completed_fields=completed_fields,
        total_fields=total_fields,
    )


# ---------------------------------------------------------------------------
# Jobs: browse, search, detail, apply, save
# ---------------------------------------------------------------------------
@app.route("/jobs")
def jobs():
    keyword = request.args.get("keyword", "").strip()
    location = request.args.get("location", "").strip()
    category = request.args.get("category", "").strip()

    if keyword or location or category:
        job_list = models.search_jobs(keyword, location, category)
    else:
        job_list = models.get_all_jobs()

    user = current_user()
    saved_ids = models.get_saved_job_ids(user["id"]) if user else set()
    applied_ids = (
        {a["job_id"] for a in models.get_user_applications(user["id"])} if user else set()
    )
    return render_template(
        "jobs.html",
        jobs=job_list,
        user=user,
        saved_ids=saved_ids,
        applied_ids=applied_ids,
        keyword=keyword,
        location=location,
        category=category,
    )


@app.route("/job/<int:job_id>")
def job_detail(job_id):
    job = models.get_job_by_id(job_id)
    if not job:
        abort(404)
    user = current_user()
    is_saved = models.is_job_saved(user["id"], job_id) if user else False
    already_applied = False
    if user:
        already_applied = any(
            a["job_id"] == job_id for a in models.get_user_applications(user["id"])
        )
    return render_template(
        "job_detail.html", job=job, user=user, is_saved=is_saved,
        already_applied=already_applied,
    )

@app.route("/job/<int:job_id>/cover_letter", methods=["POST"])
@login_required
def generate_cover_letter(job_id):
    user = current_user()
    job = models.get_job_by_id(job_id)
    if not job:
        abort(404)
        
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        from flask import jsonify
        return jsonify({"error": "Gemini API key not found. Please set GEMINI_API_KEY environment variable."}), 500

    if genai is None:
        from flask import jsonify
        return jsonify({"error": "Gemini support is not available in this environment."}), 500
        
    try:
        from flask import jsonify
        client = genai.Client(api_key=api_key)
        prompt = f"""
        Write a concise, professional cover letter for the following job application:
        Job Title: {job['title']}
        Company: {job['company']}
        Job Description: {job['description']}
        
        Candidate Name: {user['name']}
        Candidate Skills: {user['skills']}
        Candidate Experience: {user['experience']}
        
        Do not include placeholder addresses. Just the main text of the letter.
        """
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return jsonify({"cover_letter": response.text})
    except Exception as e:
        from flask import jsonify
        return jsonify({"error": str(e)}), 500


@app.route("/job/<int:job_id>/apply", methods=["POST"])
@login_required
def apply(job_id):
    user = current_user()
    job = models.get_job_by_id(job_id)
    if not job:
        abort(404)
    ok = models.apply_to_job(user["id"], job_id)
    if ok:
        flash(f"Applied to {job['title']} at {job['company']}!", "success")
    else:
        flash("You have already applied to this job.", "info")
    return redirect(url_for("job_detail", job_id=job_id))


@app.route("/job/<int:job_id>/save", methods=["POST"])
@login_required
def save_job(job_id):
    user = current_user()
    now_saved = models.toggle_saved_job(user["id"], job_id)
    if now_saved:
        flash("Job saved to your list.", "success")
    else:
        flash("Job removed from your saved list.", "info")
    return redirect(url_for("jobs"))


@app.route("/applications")
@login_required
def applications():
    user = current_user()
    apps = models.get_user_applications(user["id"])
    return render_template("applications.html", user=user, applications=apps)


@app.route("/saved")
@login_required
def saved():
    user = current_user()
    saved_jobs = models.get_saved_jobs(user["id"])
    return render_template("saved.html", user=user, jobs=saved_jobs)

@app.route("/notifications/read", methods=["POST"])
@login_required
def read_notifications():
    user = current_user()
    models.mark_notifications_read(user["id"])
    return {"status": "success"}

# ---------------------------------------------------------------------------
# Admin routes
# ---------------------------------------------------------------------------
@app.route("/admin")
@admin_required
def admin_dashboard():
    user = current_user()
    jobs = models.get_all_jobs()
    # Count total applications across all jobs
    total_apps = sum(len(models.get_job_applicants(j["id"])) for j in jobs)
    
    category_stats = models.get_jobs_by_category_stats()
    status_stats = models.get_applications_by_status_stats()
    candidate_skills = models.get_candidate_skills_stats()
    employer_skills = models.get_employer_skills_stats()
    
    return render_template(
        "admin/dashboard.html", 
        user=user, 
        jobs=jobs, 
        total_apps=total_apps,
        category_stats=category_stats,
        status_stats=status_stats,
        candidate_skills=candidate_skills,
        employer_skills=employer_skills
    )


@app.route("/admin/job/new", methods=["GET", "POST"])
@admin_required
def admin_new_job():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        company = request.form.get("company", "").strip()
        description = request.form.get("description", "").strip()
        required_skills = request.form.get("required_skills", "").strip()
        location = request.form.get("location", "").strip()
        category = request.form.get("category", "").strip()
        salary = request.form.get("salary", "").strip()
        if not title or not company or not description:
            flash("Title, company and description are required.", "danger")
        else:
            job_id = models.create_job(title, company, description, required_skills,
                              location, category, salary)
            
            # Smart Alerts
            job = models.get_job_by_id(job_id)
            users = models.get_all_users(include_admins=False)
            for u in users:
                if u["skills"]: # only try matching if they have skills
                    recs = recommendation.recommend_jobs(u, [job], top_n=1)
                    if recs and recs[0]['match_percent'] >= 80:
                        models.create_notification(
                            u['id'], 
                            f"Smart Alert: {job['title']} at {job['company']} is a {recs[0]['match_percent']}% match for you!"
                        )
                              
            flash("Job posted! Smart alerts sent to highly matched candidates.", "success")
            return redirect(url_for("admin_dashboard"))
    return render_template("admin/new_job.html", user=current_user())


@app.route("/admin/job/<int:job_id>/applicants")
@admin_required
def admin_applicants(job_id):
    job = models.get_job_by_id(job_id)
    if not job:
        abort(404)
    applicants = models.get_job_applicants(job_id)
    return render_template(
        "admin/applicants.html", user=current_user(), job=job, applicants=applicants
    )


@app.route("/admin/application/<int:app_id>/status", methods=["POST"])
@admin_required
def admin_update_status(app_id):
    status = request.form.get("status", "Applied")
    models.update_application_status(app_id, status)
    flash("Application status updated.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/job/<int:job_id>/delete", methods=["POST"])
@admin_required
def admin_delete_job(job_id):
    models.delete_job(job_id)
    flash("Job deleted.", "info")
    return redirect(url_for("admin_dashboard"))


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html", user=current_user()), 404


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 55)
    print("  JOB RECOMMENDATION PLATFORM")
    print("  Open http://127.0.0.1:5000 in your browser")
    print("  Press Ctrl+C to stop the server")
    print("=" * 55)
    app.run(port=5000, debug=True)
