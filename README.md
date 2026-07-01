# CareerPilot - Job Recommendation System

CareerPilot is an AI-powered job recommendation platform designed to help candidates find roles that perfectly align with their experience. Built with a unique **Cyber-Gothic Glassmorphism** aesthetic, it combines elegant design with smart machine learning under the hood.

## 🚀 Features

* **Smart Job Matching:** Uses a custom Machine Learning engine (TF-IDF Vectorizer + Cosine Similarity) to calculate a "Match Percentage" between candidate profiles and live job openings.
* **Applicant Dashboard:** A clean portal for users to update their skills, track applied jobs, and save opportunities for later.
* **Admin Portal:** Dedicated interface for administrators to post new job listings and review incoming applicants.
* **Unique UI/UX:** A bespoke dark-academia/cyber-gothic theme featuring blurred glass panels, dynamic background grids, and subtle tech-scanline overlays.

## 🛠️ Tech Stack

* **Backend:** Python, Flask
* **Database:** SQLite (via SQLAlchemy)
* **Frontend:** HTML5, CSS3, Bootstrap 5
* **Machine Learning:** scikit-learn (TF-IDF, Cosine Similarity)
* **Animations:** GSAP, Custom CSS Keyframes

## ⚙️ How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/careerpilot-job-portal.git
   cd careerpilot-job-portal
   ```

2. **Create and activate a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   ```

3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database (seeds mock data):**
   ```bash
   python init_db.py
   ```

5. **Run the application:**
   ```bash
   python app.py
   ```

6. **Open in your browser:**
   Navigate to `http://127.0.0.1:5000`
