from flask import Flask, render_template, request, Response, redirect
import os
import json
import csv
import io
from resume_parser import extract_text
from text_preprocessing import clean_text
from matcher import rank_resumes
from info_extractor import extract_info, extract_skills
from database import init_db, save_screening, get_all_sessions, get_session_with_candidates, delete_session, delete_all_sessions
from pdf_report import generate_pdf_report

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
ALLOWED_EXTENSIONS = {'.pdf', '.docx'}
init_db()

def is_allowed_file(filename):
    ext = os.path.splitext(filename)[1].lower()
    return ext in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload_resumes', methods=['POST'])
def upload_resumes():
    job_description_file = request.files.get('job_description_file')
    job_description_raw = request.form.get('job_description', '')

    if job_description_file and job_description_file.filename != '':
        if not is_allowed_file(job_description_file.filename):
            return render_template('error.html', message="Job description file must be a PDF or DOCX.")
        jd_path = os.path.join(app.config['UPLOAD_FOLDER'], job_description_file.filename)
        job_description_file.save(jd_path)
        try:
            job_description_raw = extract_text(jd_path)
        except Exception as e:
            return render_template('error.html', message=f"Could not read job description file: {str(e)}")

    if not job_description_raw.strip():
        return render_template('error.html', message="Please provide a job description, either pasted or as a file.")

    job_description_clean = clean_text(job_description_raw)
    jd_skills = set(extract_skills(job_description_raw))

    uploaded_files = request.files.getlist('resumes')
    resumes = []
    resume_info = {}
    skipped = []

    for file in uploaded_files:
        if file.filename == '':
            continue
        if not is_allowed_file(file.filename):
            skipped.append(f"{file.filename} (unsupported file type)")
            continue

        save_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        try:
            file.save(save_path)
            raw_text = extract_text(save_path)
            cleaned = clean_text(raw_text)
            resumes.append((file.filename, cleaned))

            info = extract_info(raw_text)
            candidate_skills = set(info["skills"])
            info["matched_skills"] = sorted(candidate_skills & jd_skills)
            resume_info[file.filename] = info
        except Exception as e:
            skipped.append(f"{file.filename} ({str(e)})")

    if not resumes:
        return render_template('error.html', message="No valid resumes could be processed. " + " ".join(skipped))

    try:
        ranked = rank_resumes(job_description_clean, resumes)
    except Exception as e:
        return render_template('error.html', message=f"Something went wrong while matching resumes: {str(e)}")

    ranked_results = []
    for name, score in ranked:
        pct = float(round(score * 100, 1))
        if pct >= 25:
            tier = "high"
        elif pct >= 10:
            tier = "mid"
        else:
            tier = "low"
        ranked_results.append({
            "filename": name,
            "score": pct,
            "tier": tier,
            "info": resume_info.get(name, {})
        })

    session_id = save_screening(job_description_raw, ranked_results)

    return render_template('results.html', ranked=ranked_results, skipped=skipped, session_id=session_id)

@app.route('/history')
def history():
    sessions = get_all_sessions()
    return render_template('history.html', sessions=sessions)

@app.route('/history/<int:session_id>')
def history_detail(session_id):
    session, candidates = get_session_with_candidates(session_id)
    if session is None:
        return render_template('error.html', message="Screening session not found.")

    parsed_candidates = []
    for c in candidates:
        parsed_candidates.append({
            "filename": c["filename"],
            "score": c["score"],
            "tier": c["tier"],
            "skills": json.loads(c["skills"]) if c["skills"] else [],
            "matched_skills": json.loads(c["matched_skills"]) if c["matched_skills"] else [],
            "education": json.loads(c["education"]) if c["education"] else [],
            "experience_years": c["experience_years"]
        })

    return render_template('session_detail.html', session=session, candidates=parsed_candidates, session_id=session_id)

@app.route('/export/<int:session_id>/csv')
def export_csv(session_id):
    session, candidates = get_session_with_candidates(session_id)
    if session is None:
        return render_template('error.html', message="Screening session not found.")

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Rank', 'Filename', 'Score (%)', 'Matched Skills', 'All Skills', 'Education', 'Experience'])

    for i, c in enumerate(candidates, start=1):
        skills = json.loads(c["skills"]) if c["skills"] else []
        matched = json.loads(c["matched_skills"]) if c["matched_skills"] else []
        education = json.loads(c["education"]) if c["education"] else []
        writer.writerow([
            i,
            c["filename"],
            c["score"],
            ", ".join(matched),
            ", ".join(skills),
            education[0] if education else "",
            c["experience_years"] or ""
        ])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename=hirehound_session_{session_id}.csv"}
    )

@app.route('/export/<int:session_id>/pdf')
def export_pdf(session_id):
    session, candidates = get_session_with_candidates(session_id)
    if session is None:
        return render_template('error.html', message="Screening session not found.")

    buffer = generate_pdf_report(session, candidates)

    return Response(
        buffer.getvalue(),
        mimetype="application/pdf",
        headers={"Content-Disposition": f"attachment;filename=hirehound_session_{session_id}.pdf"}
    )

@app.route('/history/<int:session_id>/delete', methods=['POST'])
def delete_history_item(session_id):
    delete_session(session_id)
    return redirect('/history')

@app.route('/history/clear', methods=['POST'])
def clear_history():
    delete_all_sessions()
    return redirect('/history')

if __name__ == '__main__':
    app.run(debug=True)