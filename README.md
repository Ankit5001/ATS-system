# 🧭 ATS Analyzer (Streamlit + Groq Llama 3)

A mini Applicant Tracking System that:
- Parses resumes (PDF/DOCX/TXT)
- Extracts skills, education, experience
- Compares with a job description and gives:
  - Compatibility score
  - Missing skills
  - Suggestions
- Checks ATS-friendliness (keywords, formatting, length)

## 🚀 Run Locally
```bash
git clone https://github.com/yourname/ats_analyzer.git
cd ats_analyzer
pip install -r requirements.txt
export GROQ_API_KEY="your_key_here"  # macOS/Linux
# or $Env:GROQ_API_KEY="your_key_here"  # Windows PowerShell
streamlit run app.py
