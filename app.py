import streamlit as st
import pdfplumber
from docx import Document
import io
import re

st.title("📘 Teaching Plan Generator (NAAC Format - No AI)")

uploaded_file = st.file_uploader("Upload Syllabus (PDF)", type=["pdf"])


# ---------- TEXT EXTRACTION ----------
def extract_text(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text


# ---------- SMART PARSING ----------
def parse_units(text):
    units = re.split(r'(UNIT\s*[-:]?\s*\w+)', text, flags=re.IGNORECASE)
    structured_units = []

    for i in range(1, len(units), 2):
        title = units[i].strip()
        content = units[i + 1].strip()
        structured_units.append((title, content))

    return structured_units


# ---------- AUTO OBJECTIVES ----------
def generate_objectives():
    return [
        "Understand fundamental concepts of the subject",
        "Apply theoretical knowledge to practical problems",
        "Develop analytical and problem-solving skills",
        "Enhance programming/technical skills",
        "Promote critical thinking and innovation"
    ]


# ---------- AUTO COs ----------
def generate_cos(units):
    cos = []
    for i, (title, _) in enumerate(units, start=1):
        cos.append(f"CO{i}: Understand and apply concepts from {title}")
    return cos


# ---------- WEEKLY PLAN ----------
def generate_weekly_plan(units):
    weeks = []
    week_no = 1

    for title, content in units:
        topics = content.split(".")
        for topic in topics[:3]:  # limit topics
            weeks.append((week_no, title, topic.strip()))
            week_no += 1

    return weeks


# ---------- DOC CREATION ----------
def create_doc(subject, units, objectives, cos, weekly_plan):
    doc = Document()

    doc.add_heading("TEACHING PLAN (NAAC FORMAT)", 0)

    doc.add_paragraph(f"Subject: {subject}")
    doc.add_paragraph("Academic Year: __________")
    doc.add_paragraph("Class: __________")

    # Objectives
    doc.add_heading("Course Objectives", 1)
    for obj in objectives:
        doc.add_paragraph(obj, style='List Bullet')

    # COs
    doc.add_heading("Course Outcomes", 1)
    for co in cos:
        doc.add_paragraph(co, style='List Number')

    # Weekly Plan
    doc.add_heading("Weekly Teaching Plan", 1)
    for week, unit, topic in weekly_plan:
        doc.add_paragraph(
            f"Week {week}: {unit} → {topic}\n"
            f"Method: Lecture + PPT + Discussion\n"
            f"Assessment: Assignment / Quiz"
        )

    # Units
    doc.add_heading("Unit-wise Syllabus", 1)
    for title, content in units:
        doc.add_heading(title, 2)
        doc.add_paragraph(content)

    return doc


# ---------- MAIN ----------
if uploaded_file:

    text = extract_text(uploaded_file)

    st.subheader("📄 Extracted Syllabus")
    st.text_area("", text, height=200)

    units = parse_units(text)

    st.subheader("📊 Detected Units")
    for u in units:
        st.write(u[0])

    objectives = generate_objectives()
    cos = generate_cos(units)
    weekly_plan = generate_weekly_plan(units)

    if st.button("🚀 Generate Teaching Plan"):

        doc = create_doc(
            "Extracted Subject",
            units,
            objectives,
            cos,
            weekly_plan
        )

        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)

        st.success("✅ Teaching Plan Generated")

        st.download_button(
            "📥 Download Word File",
            buffer,
            file_name="Teaching_Plan.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )