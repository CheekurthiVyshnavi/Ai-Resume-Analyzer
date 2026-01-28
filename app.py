import streamlit as st
import re
import docx2txt
import pdfplumber
import os

# ---------------------------
# Regex patterns
# ---------------------------
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"\+?\d[\d\s()-]{7,15}")  # clean regex

# Predefined keyword lists
SKILLS_DB = ["python", "java", "c++", "html", "css", "javascript", "sql", "excel", "machine learning"]
CERTIFICATIONS_DB = ["aws", "azure", "google cloud", "pmp", "scrum master", "oracle certified", "red hat"]
LANGUAGES_DB = ["english", "hindi", "french", "german", "spanish", "telugu", "tamil"]

# ---------------------------
# Extract text from resume
# ---------------------------
def extract_text(file):
    text = ""
    if file.name.endswith(".pdf"):
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    elif file.name.endswith(".docx"):
        text = docx2txt.process(file)
    elif file.name.endswith(".txt"):
        text = file.read().decode("utf-8")
    return text.lower()

# ---------------------------
# Extract details
# ---------------------------
def analyze_resume(text, job_desc=""):
    results = {}

    # Extract Name (first line heuristic)
    lines = text.split("\n")
    results["name"] = lines[0].strip().title() if lines else "Unknown"

    # Extract Email & Phone
    email_match = EMAIL_RE.search(text)
    phone_match = PHONE_RE.search(text)
    results["email"] = email_match.group() if email_match else "Not found"
    results["phone"] = phone_match.group() if phone_match else "Not found"

    # Extract Skills
    found_skills = [skill for skill in SKILLS_DB if skill in text]
    results["skills"] = found_skills

    # Extract Certifications
    found_certs = [cert for cert in CERTIFICATIONS_DB if cert in text]
    results["certifications"] = found_certs if found_certs else ["None"]

    # Extract Languages
    found_langs = [lang for lang in LANGUAGES_DB if lang in text]
    results["languages"] = found_langs if found_langs else ["Not mentioned"]

    # Extract Projects (look for "project" keyword)
    projects = []
    for line in lines:
        if "project" in line:
            projects.append(line.strip())
    results["projects"] = projects if projects else ["Not mentioned"]

    # Experience (simple check)
    if "intern" in text or "experience" in text:
        results["experience"] = "Some experience"
    else:
        results["experience"] = "0 years"

    # Education (basic check)
    if "btech" in text or "bachelor" in text or "ba" in text:
        results["education"] = "Bachelor"
    elif "master" in text or "ms" in text:
        results["education"] = "Master"
    else:
        results["education"] = "Not found"

    # Resume Category
    if results["experience"] == "0 years":
        results["category"] = "Fresher"
    elif "intern" in text:
        results["category"] = "Entry-level"
    else:
        results["category"] = "Experienced"

    # Resume Strength Score (basic scoring)
    score = len(found_skills) * 10
    results["score"] = min(score, 100)

    return results

# ---------------------------
# Streamlit UI
# ---------------------------
st.set_page_config(page_title="AI Resume Analyzer", layout="wide")

st.sidebar.header("Upload Resume")
uploaded_file = st.sidebar.file_uploader("Choose a resume file", type=["pdf", "docx", "txt"])
job_desc = st.sidebar.text_area("Paste Job Description (optional)")
analyze_btn = st.sidebar.button("Analyze Resume")

st.title("📄 AI Resume Analyzer")

if analyze_btn and uploaded_file:
    resume_text = extract_text(uploaded_file)
    results = analyze_resume(resume_text, job_desc)

    # Display results
    st.subheader("📊 Analysis Results")
    st.markdown(f"**👤 Name:** {results['name']}")
    st.markdown(f"**📧 Email:** {results['email']}")
    st.markdown(f"**📞 Phone:** {results['phone']}")
    st.markdown(f"**💼 Experience:** {results['experience']}")
    st.markdown(f"**🎓 Education:** {results['education']}")
    st.markdown(f"**📊 Resume Category:** {results['category']}")
    st.markdown(f"**⭐ Resume Strength Score:** {results['score']}/100")

    st.markdown(f"**🛠 Skills Found ({len(results['skills'])}):** {', '.join(results['skills']) if results['skills'] else 'None'}")
    st.markdown(f"**📜 Certifications:** {', '.join(results['certifications'])}")
    st.markdown(f"**🌍 Languages:** {', '.join(results['languages'])}")
    st.markdown("**💼 Projects:**")
    for proj in results['projects']:
        st.write(f"- {proj}")

    with st.expander("📃 Full Resume Text"):
        st.text(resume_text)

elif analyze_btn:
    st.warning("⚠️ Please upload a resume file.")
