import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from nltk.corpus import stopwords

# Download stopwords once (safe to call every run, it skips if already present)
nltk.download("stopwords", quiet=True)

STOPWORDS = set(stopwords.words("english"))

# Common resume/JD filler words that don't add signal
EXTRA_IGNORE = {
    "experience", "work", "team", "role", "job", "company", "years",
    "skills", "strong", "ability", "knowledge", "using", "including"
}


def tokenize(text):
    """Lowercase, remove punctuation, split into words, remove stopwords."""
    text = text.lower()
    words = re.findall(r"[a-zA-Z][a-zA-Z+#.]{1,}", text)
    return [w for w in words if w not in STOPWORDS and w not in EXTRA_IGNORE]


def calculate_match_score(resume_text, job_description):
    """Returns similarity score (0-100) between resume and job description."""
    documents = [resume_text, job_description]
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(documents)
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    return round(similarity * 100, 2)


def get_missing_keywords(resume_text, job_description, top_n=15):
    """Finds important JD keywords that are missing from the resume."""
    resume_words = set(tokenize(resume_text))
    jd_words = tokenize(job_description)

    # Count frequency of JD words to prioritize the most important ones
    freq = {}
    for word in jd_words:
        freq[word] = freq.get(word, 0) + 1

    # Sort JD keywords by importance (frequency), skip ones already in resume
    sorted_keywords = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    missing = [word for word, count in sorted_keywords if word not in resume_words]

    return missing[:top_n]


def get_matched_keywords(resume_text, job_description, top_n=15):
    """Finds important JD keywords that ARE present in the resume."""
    resume_words = set(tokenize(resume_text))
    jd_words = tokenize(job_description)

    freq = {}
    for word in jd_words:
        freq[word] = freq.get(word, 0) + 1

    sorted_keywords = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    matched = [word for word, count in sorted_keywords if word in resume_words]

    return matched[:top_n]


def analyze_resume(resume_text, job_description):
    """Main function that returns full analysis as a dictionary."""
    score = calculate_match_score(resume_text, job_description)
    missing = get_missing_keywords(resume_text, job_description)
    matched = get_matched_keywords(resume_text, job_description)

    if score >= 75:
        verdict = "Excellent Match"
    elif score >= 50:
        verdict = "Good Match"
    elif score >= 30:
        verdict = "Average Match"
    else:
        verdict = "Needs Improvement"

    return {
        "score": score,
        "verdict": verdict,
        "matched_keywords": matched,
        "missing_keywords": missing,
    }