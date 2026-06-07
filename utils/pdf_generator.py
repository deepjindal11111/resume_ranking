from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

def generate_pdf(resume):
    folder = "static/resumes"
    os.makedirs(folder, exist_ok=True)

    file_path = f"{folder}/{resume.full_name}_{resume.id}.pdf"

    c = canvas.Canvas(file_path, pagesize=letter)

    y = 750
    c.drawString(100,y,resume.full_name)
    y -= 20
    c.drawString(100,y,"Skills: " + resume.skills)
    y -= 20
    c.drawString(100,y,"Experience: " + resume.experience)
    y -= 20
    c.drawString(100,y,"Education: " + resume.education)
    y -= 20
    c.drawString(100,y,"ATS Score: " + str(resume.ats_score))

    c.save()

    return file_path