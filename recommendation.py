"""
recommendation.py
The Advanced Machine Learning recommendation engine.

This module uses Deep Learning Embeddings (Sentence Transformers) for Semantic Search.
Instead of just matching exact keywords, it understands the *meaning* behind the text.
"""

import re

try:
    import numpy as np
    from sentence_transformers import SentenceTransformer
    from sklearn.metrics.pairwise import cosine_similarity
    _ML_AVAILABLE = True
except ImportError:
    np = None
    SentenceTransformer = None
    cosine_similarity = None
    _ML_AVAILABLE = False

import models

# Global model variable to avoid reloading it on every request
_model = None


def get_model():
    """Lazy load the sentence transformer model or fall back to keyword matching."""
    global _model
    if _model is None:
        if not _ML_AVAILABLE:
            print("[ML] sentence-transformers not installed; using keyword-based matching.")
            _model = "fallback"
        else:
            print("[ML] Loading SentenceTransformer model...")
            _model = SentenceTransformer('all-MiniLM-L6-v2')
    return _model


def _tokenize(text):
    return re.findall(r"[a-zA-Z0-9#+./-]+", (text or "").lower())


def _keyword_similarity(text_a, text_b):
    tokens_a = set(_tokenize(text_a))
    tokens_b = set(_tokenize(text_b))
    if not tokens_a or not tokens_b:
        return 0.0
    overlap = tokens_a & tokens_b
    union = tokens_a | tokens_b
    return len(overlap) / len(union) if union else 0.0

def build_user_text(user):
    """Combine profile fields into a descriptive paragraph for the embedding model."""
    fields = [
        f"Skills: {user['skills'] or ''}.",
        f"Experience: {user['experience'] or ''}.",
        f"Education: {user['education'] or ''}.",
        f"Preferred Category: {user['preferred_category'] or ''}.",
        f"Location: {user['location'] or ''}."
    ]
    return " ".join(fields).strip()

def build_job_text(job):
    """Combine job fields into a descriptive paragraph for the embedding model."""
    fields = [
        f"Job Title: {job['title'] or ''}.",
        f"Required Skills: {job['required_skills'] or ''}.",
        f"Category: {job['category'] or ''}.",
        f"Location: {job['location'] or ''}.",
        f"Description: {job['description'] or ''}."
    ]
    return " ".join(fields).strip()


def recommend_jobs(user, jobs, top_n=10):
    """
    Return the top_n jobs most similar to the user's profile using Deep Learning embeddings.
    """
    if not jobs or not user:
        return []

    user_text = build_user_text(user)
    
    # If the user has an empty profile, we cannot do content-based matching.
    if len(user_text) < 30: # arbitrary small threshold for 'basically empty'
        return []

    job_texts = [build_job_text(job) for job in jobs]

    model = get_model()

    if model == "fallback":
        scored = []
        for job, job_text in zip(jobs, job_texts):
            score = _keyword_similarity(user_text, job_text)
            match_pct = max(0, min(99, int(round(score * 100))))
            scored.append(
                {
                    "job": job,
                    "score": float(score),
                    "match_percent": match_pct,
                }
            )
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_n]

    # Generate dense vector embeddings for the user and all jobs
    # This maps the text into a 384-dimensional semantic space
    user_embedding = model.encode([user_text])
    job_embeddings = model.encode(job_texts)

    # Compute cosine similarity
    similarities = cosine_similarity(user_embedding, job_embeddings).flatten()

    # Pair each job with its score and sort descending.
    scored = []
    for job, score in zip(jobs, similarities):
        # We cap the percentage at 99% and ensure it doesn't go below 0
        match_pct = max(0, min(99, int(round(score * 100))))
        
        scored.append(
            {
                "job": job,
                "score": float(score),
                "match_percent": match_pct,
            }
        )
        
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_n]


if __name__ == "__main__":
    print("=" * 60)
    print("ADVANCED ML ENGINE - SELF TEST")
    print("=" * 60)

    class FakeRow(dict):
        __getattr__ = dict.__getitem__

    test_user = FakeRow(
        name="Test User",
        skills="React, Node.js, Frontend Development",
        experience="3 years building web apps",
        education="B.Sc Computer Science",
        preferred_category="Software Engineering",
        location="Remote",
    )

    jobs = models.get_all_jobs()
    if not jobs:
        print("[!] No jobs found. Run `python init_db.py` first.")
    else:
        recs = recommend_jobs(test_user, jobs, top_n=5)
        print(f"\nUser profile: {test_user['name']}")
        print(f"Skills: {test_user['skills']}\n")
        print("TOP 5 SEMANTIC MATCHES:")
        print("-" * 60)
        for i, rec in enumerate(recs, 1):
            print(
                f"{i}. [{rec['match_percent']}% match] {rec['job']['title']} "
                f"@ {rec['job']['company']} ({rec['job']['location']})"
            )
        print("\n[ok] Recommendation engine is working.")
