# CareerPilot - Job Recommendation System

CareerPilot is an advanced AI-powered job recommendation platform designed to help candidates find roles that perfectly align with their experience. Built with a unique **Cyber-Gothic** aesthetic, it combines elegant design with state-of-the-art Natural Language Processing (NLP) and Generative AI under the hood.

## 🚀 Key Features

* **Deep Semantic Job Matching:** Upgraded from standard TF-IDF to a state-of-the-art Deep Learning model (`sentence-transformers/all-MiniLM-L6-v2`). This allows the platform to understand the *meaning* behind skills and job descriptions, calculating highly accurate match percentages even when exact keywords differ.
* **AI Cover Letter Generator:** Integrated with the **Google Gemini API**. With a single click, candidates can automatically generate highly personalized, persuasive cover letters tailored specifically to their profile and the job they are applying for.
* **Smart Resume Parsing:** Uses PyMuPDF and `spaCy` to automatically read uploaded PDF resumes, extracting candidate skills and experience seamlessly to build out their profile.
* **Real-time Smart Alerts:** A robust notification system that instantly alerts candidates (via an in-app notification bell) whenever an administrator posts a new job that is an >80% semantic match with their profile.
* **Admin Analytics Dashboard:** A comprehensive administrative portal featuring interactive Chart.js visualizations that track platform usage, application statuses, and directly compare candidate skills against employer requirements.
* **Unique UI/UX:** A bespoke dark-academia/cyber-gothic theme featuring blurred glass panels (`.btn-glass`), dynamic background grids, and subtle tech-scanline overlays.

## 🛠️ Tech Stack

* **Backend:** Python, Flask
* **Database:** SQLite3 (Custom stateless helper layer)
* **Frontend:** HTML5, Vanilla CSS3, Bootstrap 5, Chart.js
* **AI & NLP:** 
  * `sentence-transformers` (Hugging Face semantic embeddings)
  * `spacy` (Named Entity Recognition for resumes)
  * `google-genai` (Generative AI for Cover Letters)
* **Document Processing:** PyMuPDF (`fitz`)

## ⚙️ How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Manavv911/CareerPilot-job-recommmendation-system.git
   cd CareerPilot-job-recommmendation-system
   ```

2. **Activate the Virtual Environment:**
   *(Ensure you are using the provided `.venv` directory which contains the heavy ML dependencies)*
   ```powershell
   .\.venv\Scripts\activate
   ```

3. **Install Dependencies & NLP Models:**
   *(If not already installed in the environment)*
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```

4. **Configure your API Key:**
   Create a `.env` file in the root directory and add your Google Gemini API key to enable the AI Cover Letter Generator:
   ```env
   GEMINI_API_KEY="your_api_key_here"
   ```

5. **Initialize the database (seeds mock data):**
   ```bash
   python init_db.py
   ```

6. **Run the application:**
   ```bash
   python app.py
   ```

7. **Open in your browser:**
   Navigate to `http://127.0.0.1:5000`
