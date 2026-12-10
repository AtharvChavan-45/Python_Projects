import streamlit as st
import PyPDF2
from groq import Groq
import json
import time

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="AI Resume ATS Analyzer",
    page_icon="📄",
    layout="centered"
)

# --- HELPER FUNCTIONS ---
def extract_text_from_pdf(pdf_file):
    """Extracts text from the uploaded PDF file."""
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in pdf_reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted
    return text

def analyze_resume(resume_text, role, experience, api_key):
    """Sends the resume text to Groq AI for ATS analysis."""
    client = Groq(api_key=api_key)
    
    prompt = f"""
    You are an expert Applicant Tracking System (ATS) and a senior Technical Recruiter.
    Please evaluate the following resume for a {experience} {role} position.
    
    RESUME TEXT:
    {resume_text}
    
    Analyze the resume against standard industry expectations for this role and experience level.
    Respond ONLY with a valid JSON object using this exact structure. Do not include markdown formatting or any other text outside the JSON:
    {{
      "ats_score": <an integer between 0 and 100 representing the ATS match score>,
      "good_things": [
        "<point 1 explaining a strong area>",
        "<point 2 explaining a strong area>",
        "<point 3 explaining a strong area>"
      ],
      "improvement_areas": [
        "<point 1 explaining what lowers the score>",
        "<point 2 explaining what lowers the score>",
        "<point 3 explaining what lowers the score>"
      ]
    }}
    """
    
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that outputs strictly valid JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.3 # Low temperature for more analytical consistency
        )
        
        # Parse the JSON response
        result_json = json.loads(response.choices[0].message.content)
        return result_json
    except Exception as e:
        return {"error": str(e)}

# --- MAIN UI ---
st.markdown("<h1 style='text-align: center;'>📄 AI Resume ATS Analyzer</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: gray;'>Upload your resume, see your ATS score, and get actionable feedback instantly.</p>", unsafe_allow_html=True)
st.divider()

# Sidebar for Configuration
with st.sidebar:
    st.header("⚙️ Settings")
    groq_api_key = st.text_input("Enter your Groq API Key", type="password", help="Get your free API key at console.groq.com")
    st.markdown("---")
    st.markdown("### How it works:")
    st.markdown("1. We extract the text from your PDF.")
    st.markdown("2. The AI compares your resume to industry standards for the target role.")
    st.markdown("3. You get a score out of 100 and clear feedback.")

# Form Inputs
st.subheader("1. Job Details")
col1, col2 = st.columns(2)
with col1:
    experience_level = st.selectbox(
        "Experience Level",
        ["Entry Level (0-2 years)", "Mid Level (3-5 years)", "Senior Level (5+ years)"]
    )
with col2:
    target_role = st.text_input("Target Role", placeholder="e.g., Python Developer, MERN Stack, Data Scientist")

st.markdown("<br>", unsafe_allow_html=True)

# Upload Section
st.subheader("2. Upload Resume")
uploaded_file = st.file_uploader("Upload your resume in PDF format", type=["pdf"])

# Processing Flow
if uploaded_file is not None:
    st.success("Your resume has been uploaded successfully! ✅")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    if st.button("Start Analyzing My Resume", type="primary", use_container_width=True):
        if not groq_api_key:
            st.error("⚠️ Please enter your Groq API Key in the sidebar to continue.")
        elif not target_role.strip():
            st.warning("⚠️ Please enter the role you are applying for.")
        else:
            # Loading animation using st.spinner
            with st.spinner("Extracting text and analyzing with AI... This might take a few seconds ⏳"):
                # Add a tiny visual pause for a "classic loading" feel
                time.sleep(1) 
                
                # Extract Text
                resume_text = extract_text_from_pdf(uploaded_file)
                
                if not resume_text.strip():
                    st.error("❌ Could not extract text from the PDF. Please make sure it is a readable document and not an image.")
                else:
                    # Fetch AI Analysis
                    analysis = analyze_resume(resume_text, target_role, experience_level, groq_api_key)
                    
                    if "error" in analysis:
                        st.error(f"❌ An error occurred during analysis: {analysis['error']}")
                    else:
                        st.divider()
                        st.markdown("<h2 style='text-align: center;'>📊 Analysis Results</h2>", unsafe_allow_html=True)
                        
                        # Section 1: ATS Score
                        score = analysis.get("ats_score", 0)
                        st.markdown(f"<h3 style='text-align: center;'>Your ATS Score: {score} / 100</h3>", unsafe_allow_html=True)
                        st.progress(score / 100)
                        
                        st.markdown("<br>", unsafe_allow_html=True)
                        
                        # Sections 2 & 3: Feedback
                        feedback_col1, feedback_col2 = st.columns(2)
                        
                        with feedback_col1:
                            st.success("### ✅ Good Things in Resume")
                            good_points = analysis.get("good_things", [])
                            if good_points:
                                for point in good_points:
                                    st.markdown(f"- {point}")
                            else:
                                st.write("No positive points found.")
                                
                        with feedback_col2:
                            st.error("### ⚠️ Things Affecting Your Score")
                            bad_points = analysis.get("improvement_areas", [])
                            if bad_points:
                                for point in bad_points:
                                    st.markdown(f"- {point}")
                            else:
                                st.write("No major issues found!")