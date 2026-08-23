from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def rank_resumes(job_description, resumes):
    """
    job_description: cleaned job description text (string)
    resumes: list of (filename, cleaned_text) tuples
    returns: list of (filename, score) sorted highest first
    """
    documents = [job_description] + [text for _, text in resumes]

    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(documents)

    job_vector = tfidf_matrix[0:1]
    resume_vectors = tfidf_matrix[1:]

    scores = cosine_similarity(job_vector, resume_vectors)[0]

    ranked = [(resumes[i][0], scores[i]) for i in range(len(resumes))]
    ranked.sort(key=lambda x: x[1], reverse=True)

    return ranked