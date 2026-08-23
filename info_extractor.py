import re
import spacy
from spacy.matcher import PhraseMatcher

nlp = spacy.load("en_core_web_sm")

SKILLS_LIST = [
    "python", "java", "javascript", "sql", "html", "css", "react", "node.js",
    "flask", "django", "machine learning", "data analysis", "excel",
    "project management", "communication", "teamwork", "leadership",
    "customer service", "microsoft office", "c++", "c#", "git", "docker",
    "aws", "cloud computing", "nlp", "deep learning", "tensorflow", "pandas",
    "numpy", "power bi", "tableau", "problem solving", "time management",
    "php", "ruby", "swift", "kotlin", "typescript", "mongodb", "mysql",
    "postgresql", "linux", "agile", "scrum", "figma", "photoshop",
    "content writing", "social media", "marketing", "sales", "accounting"
]

matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
patterns = [nlp.make_doc(skill) for skill in SKILLS_LIST]
matcher.add("SKILLS", patterns)

EDUCATION_KEYWORDS = [
    "bachelor", "master", "phd", "b.sc", "bsc", "m.sc", "msc", "diploma",
    "degree", "university", "college", "b.a", "m.a", "associate degree"
]


def extract_skills(text):
    doc = nlp(text)
    matches = matcher(doc)
    found = set()
    for match_id, start, end in matches:
        found.add(doc[start:end].text.lower())
    return sorted(found)


def extract_education(raw_text):
    lines = raw_text.split("\n")
    matches = []
    for line in lines:
        lower = line.lower()
        if any(keyword in lower for keyword in EDUCATION_KEYWORDS):
            cleaned_line = line.strip()
            if cleaned_line and cleaned_line not in matches:
                matches.append(cleaned_line)
    return matches[:3]


def extract_experience_years(raw_text):
    pattern = r"(\d+)\+?\s*(?:years|yrs)\s*(?:of)?\s*experience"
    match = re.search(pattern, raw_text.lower())
    if match:
        return match.group(1) + " years"
    return None


def extract_info(raw_text):
    return {
        "skills": extract_skills(raw_text),
        "education": extract_education(raw_text),
        "experience_years": extract_experience_years(raw_text)
    }