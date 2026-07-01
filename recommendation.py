"""
recommendation.py
The Machine Learning recommendation engine.

This module implements CONTENT-BASED FILTERING using two classic NLP/ML techniques:

    1. TF-IDF Vectorization  (Term Frequency - Inverse Document Frequency)
       Converts text (a user's profile, a job's description) into a numeric vector.
       Words that are frequent in one document but rare across all documents
       get higher weights, so they matter more for matching.

    2. Cosine Similarity
       Measures how similar two vectors (and therefore two texts) are by computing
       the cosine of the angle between them. Score ranges from 0 (no similarity)
       to 1 (identical).

How recommendations are produced:
    - Build a single "profile text" for the user from their skills + experience +
      education + preferred category + location.
    - Build a "job text" for every job from its title + required skills +
      description + category + location.
    - Vectorize everything with TfidfVectorizer.
    - Compute cosine similarity between the user vector and each job vector.
    - Sort jobs by similarity score (highest first) and return the top N.

This is a genuine, widely-used ML approach for recommendation systems and is
straightforward to explain in a project presentation / viva.
"""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import models


def build_user_text(user):
    """Combine all profile fields into one text document for the user."""
    fields = [
        user["skills"] or "",
        user["experience"] or "",
        user["education"] or "",
        user["preferred_category"] or "",
        user["location"] or "",
    ]
    # Repeat skills 3x so they carry more weight in the matching
    skills_boost = (user["skills"] or "") + " " + (user["skills"] or "")
    return " ".join([skills_boost] + fields).strip()


def build_job_text(job):
    """Combine all job fields into one text document."""
    fields = [
        job["title"] or "",
        job["required_skills"] or "",
        job["description"] or "",
        job["category"] or "",
        job["location"] or "",
    ]
    # Repeat title & required_skills so they weigh more
    boost = (job["title"] or "") + " " + (job["required_skills"] or "")
    return " ".join([boost] + fields).strip()


def recommend_jobs(user, jobs, top_n=10):
    """
    Return the top_n jobs most similar to the user's profile.

    Args:
        user: a sqlite Row (dict-like) with profile fields
        jobs: a list of job Rows
        top_n: number of recommendations to return

    Returns:
        List of dicts: [{job: <job row>, score: <0..1>, match_percent: <int>}, ...]
        sorted by score descending.
    """
    if not jobs or not user:
        return []

    user_text = build_user_text(user)
    job_texts = [build_job_text(job) for job in jobs]

    # If the user has an empty profile, we cannot do content-based matching.
    if not user_text.strip():
        return []

    # Combine user text + all job texts into one corpus for TF-IDF fitting.
    documents = [user_text] + job_texts

    # Create the TF-IDF vectorizer.
    #   - lowercase=True        : ignore case
    #   - token_pattern         : keep words AND numbers (e.g., "python3", "c++")
    #   - stop_words='english'  : drop common filler words ("the", "and", ...)
    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        token_pattern=r"(?u)\b\w[\w\+#]*\b",
    )

    # Fit the vectorizer on the whole corpus and transform into a matrix.
    tfidf_matrix = vectorizer.fit_transform(documents)

    # Row 0 is the user, rows 1..n are the jobs.
    user_vector = tfidf_matrix[0]
    job_vectors = tfidf_matrix[1:]

    # Cosine similarity between the user and every job (returns an array).
    similarities = cosine_similarity(user_vector, job_vectors).flatten()

    # Pair each job with its score and sort descending.
    scored = []
    for job, score in zip(jobs, similarities):
        scored.append(
            {
                "job": job,
                "score": float(score),
                "match_percent": int(round(score * 100)),
            }
        )
    scored.sort(key=lambda x: x["score"], reverse=True)

    return scored[:top_n]


# ----------------------------------------------------------------------------
# Quick self-test: run `python recommendation.py` to verify the engine works.
# ----------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("JOB RECOMMENDATION ENGINE - SELF TEST")
    print("=" * 60)

    # Build a fake user profile (a machine-learning enthusiast)
    class FakeRow(dict):
        __getattr__ = dict.__getitem__

    test_user = FakeRow(
        name="Test User",
        skills="Python, Machine Learning, SQL, Pandas, scikit-learn",
        experience="2 years building ML models",
        education="B.Tech Computer Science",
        preferred_category="Machine Learning",
        location="Bangalore",
    )

    # Pull real jobs from the database
    jobs = models.get_all_jobs()
    if not jobs:
        print("[!] No jobs found. Run `python init_db.py` first.")
    else:
        recs = recommend_jobs(test_user, jobs, top_n=5)
        print(f"\nUser profile: {test_user['name']}")
        print(f"Skills: {test_user['skills']}\n")
        print("TOP 5 RECOMMENDED JOBS:")
        print("-" * 60)
        for i, rec in enumerate(recs, 1):
            print(
                f"{i}. [{rec['match_percent']}% match] {rec['job']['title']} "
                f"@ {rec['job']['company']} ({rec['job']['location']})"
            )
        print("\n[ok] Recommendation engine is working.")
