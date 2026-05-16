from flask import Flask, render_template, request, send_file
import os
import PyPDF2
from reportlab.pdfgen import canvas

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

skills_list = [
    "python",
    "html",
    "css",
    "javascript",
    "java",
    "react",
    "nodejs",
    "mysql",
    "mongodb",
    "flask"
]

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():

    if 'resume' not in request.files:
        return "No File Uploaded"

    file = request.files['resume']

    if file.filename == '':
        return "No Selected File"

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)

    file.save(filepath)

    text = ""

    with open(filepath, 'rb') as pdf_file:

        try:
            reader = PyPDF2.PdfReader(pdf_file)

            for page in reader.pages:

                extracted = page.extract_text()

                if extracted:
                    text += extracted

        except:
            return "Invalid PDF File"

    text = text.lower()

    found_skills = []

    for skill in skills_list:

        if skill in text:
            found_skills.append(skill)

    # ATS Score
    ats_score = len(found_skills) * 10

    if ats_score > 100:
        ats_score = 100

    # Suggestions
    suggestions = []

    if "react" not in found_skills:
        suggestions.append("Learn React for frontend development")

    if "mongodb" not in found_skills:
        suggestions.append("Add database skills like MongoDB")

    if ats_score < 50:
        suggestions.append("Improve your resume by adding more technical skills")

    return render_template(
        'result.html',
        skills=found_skills,
        score=ats_score,
        suggestions=suggestions
    )


@app.route('/download-report')
def download_report():

    pdf_path = "resume_report.pdf"

    c = canvas.Canvas(pdf_path)

    c.setFont("Helvetica-Bold", 20)
    c.drawString(150, 800, "Resume Analysis Report")

    c.setFont("Helvetica", 14)
    c.drawString(100, 740, "ATS Score Analysis")
    c.drawString(100, 700, "Report Generated Successfully")

    c.save()

    return send_file(pdf_path, as_attachment=True)


if __name__ == '__main__':
    app.run(debug=True)