# CareerPilot - Job Recommendation System

## 📖 Project Overview
CareerPilot is a next-generation, AI-powered job recommendation platform designed to bridge the gap between candidate skills and employer requirements. Finding the perfect role can often feel like searching for a needle in a haystack—CareerPilot streamlines this process by leveraging Natural Language Processing (NLP) to parse candidate profiles and match them against live job openings.

Built with a bespoke **Vibrant Purple Glassmorphism** aesthetic, the platform marries high-end, modern visual design with robust machine learning under the hood. Whether you are a candidate tracking your applications or an administrator managing incoming talent, CareerPilot provides a seamless, intuitive, and visually striking experience.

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
