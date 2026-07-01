import os
from flask import Flask, render_template, request, flash, redirect, url_for
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from utils.pdf_parser import extract_text_from_pdf, extract_email, extract_phone
from utils.analyzer import analyze_resume

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key-change-this")

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    if "resume" not in request.files:
        flash("No resume file uploaded.")
        return redirect(url_for("index"))

    file = request.files["resume"]
    job_description = request.form.get("job_description", "").strip()

    if file.filename == "":
        flash("No file selected.")
        return redirect(url_for("index"))

    if not job_description:
        flash("Please paste a job description.")
        return redirect(url_for("index"))

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        try:
            resume_text = extract_text_from_pdf(filepath)
        except ValueError as e:
            flash(str(e))
            os.remove(filepath)
            return redirect(url_for("index"))

        result = analyze_resume(resume_text, job_description)
        email = extract_email(resume_text)
        phone = extract_phone(resume_text)

        os.remove(filepath)  # cleanup after processing

        return render_template(
            "result.html",
            score=result["score"],
            verdict=result["verdict"],
            matched=result["matched_keywords"],
            missing=result["missing_keywords"],
            email=email,
            phone=phone,
            filename=filename,
        )
    else:
        flash("Only PDF files are allowed.")
        return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)