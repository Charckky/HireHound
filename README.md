 HireHound

Resume screening and candidate matching system built with Python and Flask. Uses TF-IDF and cosine similarity to score resumes against a job description, and spaCy to pull out skills, education, and experience.

Final year project, BSc Computer Science.

 Features

- Upload multiple resumes (PDF or DOCX)
- Job description input by paste or file upload
- TF-IDF + cosine similarity scoring
- Skill, education, and experience extraction (spaCy)
- Shows which skills matched between resume and job description
- Screening history stored in SQLite, can be deleted/cleared
- Export results to CSV or PDF
- Dark mode

 Stack

Python, Flask, scikit-learn, spaCy, NLTK, pdfplumber, python-docx, SQLite, reportlab

 How it works

1. Extract text from job description and resumes (PDF/DOCX)
2. Clean text - lowercase, remove stopwords, lemmatize
3. Vectorize job description and resumes with TF-IDF
4. Compute cosine similarity between job description vector and each resume vector
5. Rank resumes by score
6. Extract skills with spaCy PhraseMatcher, education/experience with regex
7. Save results to SQLite

 Project structure

```
app.py                 Flask routes
resume_parser.py        PDF/DOCX text extraction
text_preprocessing.py    text cleaning
matcher.py               TF-IDF + cosine similarity
info_extractor.py        skills/education/experience extraction
database.py              SQLite functions
pdf_report.py            PDF export
templates/               HTML templates
static/style.css         CSS
uploads/                 uploaded files
```

 Setup

```
python -m venv venv
venv\Scripts\activate
pip install flask scikit-learn spacy nltk pdfplumber python-docx reportlab
python -m spacy download en_core_web_sm
python -m nltk.downloader stopwords punkt
python app.py
```

Runs on http://127.0.0.1:5000

 Limitations

- TF-IDF matches on word overlap, no synonym recognition (e.g. JS vs JavaScript)
- Skill list is predefined, not dynamic
- No OCR, text-based PDF/DOCX only

 Author

Prince Senanu Afari(Charcky)