import streamlit as st
from core.parser import parse_resume

from core.analyzer import llm_extract, llm_score, llm_ats

st.set_page_config(
    page_title="ATS Analyzer (Groq + Llama 3)",
    page_icon="🧭",
    layout="wide",
)

st.title("🧭 ATS Analyzer — Groq + Llama 3")

with st.sidebar:
    st.header("Settings")
    model = st.selectbox(
        "LLM Model",
        ["llama3-70b-8192", "llama3-8b-8192"],
        index=0,
        help="Choose a Llama 3 model served by Groq",
    )
    temperature = st.slider("Temperature", 0.0, 1.0, 0.2, 0.1)
    st.markdown("---")
    st.caption("Environment: requires GROQ_API_KEY")

col_left, col_right = st.columns([1, 1])

with col_left:
    resume_file = st.file_uploader(
        "Upload Resume (PDF/DOCX/TXT)",
        type=["pdf", "docx", "txt"],
        help="Upload your resume for parsing",
    )
    jd_text = st.text_area(
        "Paste Job Description",
        height=220,
        help="Paste the full JD here to compare against your resume",
    )
    analyze = st.button("Analyze Resume vs JD", type="primary", use_container_width=True)

with col_right:
    st.subheader("Quick Tips")
    st.markdown(
        "- Keep formatting simple (no tables/graphics).\n"
        "- Use standard section headings (Experience, Education, Skills).\n"
        "- Match keywords from the JD where truthful.\n"
        "- Keep to 1–2 pages; quantify impact with metrics."
    )

st.markdown("---")

if analyze:
    if not resume_file:
        st.error("Please upload a resume file.")
        st.stop()
    if not jd_text.strip():
        st.error("Please paste the job description.")
        st.stop()

    with st.spinner("Parsing resume text..."):
        resume_text = parse_resume(resume_file)


    if not resume_text.strip():
        st.error("Could not parse text from the uploaded resume.")
        st.stop()

    # Tabs
    tab_summary, tab_match, tab_ats, tab_raw = st.tabs([
        "Summary", "Compatibility", "ATS Check", "Raw Text",
    ])

    # Summary Tab
    with tab_summary:
        st.subheader("📄 Resume Summary")
        extraction = llm_extract(resume_text, model=model, temperature=temperature)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Skills Found", len(extraction.skills))
        with c2:
            st.metric("Education Entries", len(extraction.education))
        with c3:
            st.metric("Words (approx)", len(resume_text.split()))

        st.markdown("#### Skills")
        st.write(", ".join(extraction.skills) if extraction.skills else "No skills detected.")

        st.markdown("#### Education")
        for edu in extraction.education or ["No education items detected."]:
            st.write(f"• {edu}")

        st.markdown("#### Experience Summary")
        st.write(extraction.experience_summary or "No experience summary detected.")

    # Compatibility Tab
    with tab_match:
        st.subheader("🎯 JD Compatibility")
        report = llm_score(resume_text, jd_text, model=model, temperature=temperature)

        st.markdown("**Overall Score**")
        st.progress(report.score)
        c1, c2 = st.columns([1, 2])
        with c1:
            st.metric("Compatibility", f"{report.score}%")
        with c2:
            st.caption(report.reasoning)

        st.markdown("#### Missing / Weak Skills")
        st.write(report.missing_skills or "No major gaps detected.")

        st.markdown("#### Suggestions")
        st.write(report.suggestions or "No specific suggestions returned.")

        st.markdown("#### Keyword Coverage")
        covered = [k for k, v in report.keyword_coverage.items() if v]
        missing = [k for k, v in report.keyword_coverage.items() if not v]
        st.write("**Covered:**", ", ".join(covered) or "None")
        st.write("**Not Covered:**", ", ".join(missing) or "None")

    # ATS Tab
    with tab_ats:
        st.subheader("🧪 ATS Friendliness")
        ats = llm_ats(resume_text, model=model, temperature=temperature)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("ATS Friendly?", "Yes" if ats.is_ats_friendly else "No")
        with c2:
            st.metric("Resume Length (words)", ats.length_words)
        with c3:
            st.metric("Issues", len(ats.issues))

        st.markdown("#### Issues")
        st.write(ats.issues or "No critical ATS issues detected.")

        st.markdown("#### Warnings")
        st.write(ats.warnings or "No warnings.")

    # Raw Text Tab
    with tab_raw:
        st.subheader("🧾 Parsed Resume Text (Raw)")
        st.text_area("Resume Text", resume_text, height=350)

else:
    st.info("Upload a resume and paste a job description, then click **Analyze**.")
