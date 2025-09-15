from flask import Flask, render_template, request, send_file
from io import BytesIO
from xhtml2pdf import pisa

# ✅ Import HuggingFace summarizer
from transformers import pipeline

# ✅ Load HuggingFace model (Free & No API key needed)
summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")

# ✅ Function to generate summary
def generate_summary(name, skills, experience):
    content = f"My name is {name}. My skills include: {skills}. I have experience in {experience}."
    result = summarizer(content, max_length=80, min_length=30, do_sample=False)
    return result[0]['summary_text']

# ✅ Flask App
app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():
    name = request.form["name"]
    email = request.form["email"]
    phone = request.form["phone"]
    education = request.form["education"]
    skills = request.form["skills"]
    experience = request.form["experience"]
    template = request.form["template"]

    summary = generate_summary(name, skills, experience)

    return render_template(template,
                           name=name,
                           email=email,
                           phone=phone,
                           education=education,
                           skills=skills,
                           experience=experience,
                           summary=summary,
                           template=template,
                           show_button=True)

@app.route('/download', methods=['POST'])
def download():
    name = request.form['name']
    email = request.form['email']
    phone = request.form['phone']
    education = request.form['education']
    skills = request.form['skills']
    experience = request.form['experience']
    template = request.form['template']
    summary = request.form.get('summary', '')

    html = render_template(template,
        name=name,
        email=email,
        phone=phone,
        education=education,
        skills=skills,
        experience=experience,
        summary=summary,
        show_button=False
    )

    pdf_buffer = BytesIO()
    pisa_status = pisa.CreatePDF(html, dest=pdf_buffer)

    if pisa_status.err:
        return "PDF generation failed!"

    pdf_buffer.seek(0)
    return send_file(pdf_buffer, as_attachment=True, download_name="resume.pdf", mimetype='application/pdf')

if __name__ == "__main__":
    app.run(debug=True)
