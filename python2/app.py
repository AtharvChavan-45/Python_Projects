import streamlit as st
import PyPDF2
from groq import Groq
import time

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="AI PDF Summarizer",
    page_icon="📑",
    layout="centered"
)

# --- SESSION STATE INITIALIZATION ---
# This checks if an API key is already saved in the current session
if "groq_api_key" not in st.session_state:
    st.session_state["groq_api_key"] = ""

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

def summarize_text(text, length, ai_type, api_key):
    """Sends the extracted text to Groq AI for summarization."""
    client = Groq(api_key=api_key)
    
    # Map user choices to specific Groq models
    model_name = "llama-3.1-8b-instant" if ai_type == "Standard AI" else "llama-3.3-70b-versatile"
    
    if length == "Short":
        length_instruction = "Provide a brief, high-level summary in 3-5 sentences."
    elif length == "Medium":
        length_instruction = "Provide a detailed summary in 2-3 short paragraphs, highlighting the main points."
    else:
        length_instruction = "Provide a comprehensive, long-form summary with bullet points for key takeaways."

    prompt = f"""
    You are an expert document summarizer. Please summarize the following text.
    
    Instructions: {length_instruction}
    
    DOCUMENT TEXT:
    {text}
    """
    
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are a helpful and concise AI assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=2048
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"

# --- MAIN UI ---
st.markdown("<h1 style='text-align: center;'>📑 AI PDF Summarizer</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: gray;'>Easily summarize long documents into short, readable insights.</p>", unsafe_allow_html=True)
st.divider()

# Sidebar for Configuration
with st.sidebar:
    st.header("⚙️ Settings")
    
    # The value is tied directly to st.session_state["groq_api_key"]
    user_key = st.text_input(
        "Enter your Groq API Key", 
        value=st.session_state["groq_api_key"],
        type="password", 
        help="Get your free API key at console.groq.com"
    )
    
    # Save the key to the session state if the user entered it
    if user_key:
        st.session_state["groq_api_key"] = user_key
        st.success("Key saved for this session! 🔒")
        
    st.markdown("---")
    st.markdown("### How it works:")
    st.markdown("1. Upload any text-based PDF.")
    st.markdown("2. Choose your summary length and AI capability.")
    st.markdown("3. Get your summary instantly!")

# --- UPLOAD SECTION ---
st.subheader("1. Upload Document")
uploaded_file = st.file_uploader("Upload your PDF file here", type=["pdf"])

# Processing Flow
if uploaded_file is not None:
    st.success("Your PDF has been uploaded successfully! ✅")
    st.divider()
    
    # --- CONFIGURATION SECTION ---
    st.subheader("2. Summary Settings")
    
    col1, col2 = st.columns(2)
    with col1:
        summary_length = st.radio(
            "Select Summary Length",
            ["Short", "Medium", "Long"],
            index=1
        )
    with col2:
        ai_capability = st.radio(
            "Select AI Engine",
            ["Standard AI", "Advanced AI"],
            index=0,
            help="Standard is faster. Advanced is better for complex documents."
        )
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # --- ACTION BUTTON ---
    if st.button("Start Summarize PDF", type="primary", use_container_width=True):
        # Read the saved key directly from session state
        saved_key = st.session_state["groq_api_key"]
        
        if not saved_key:
            st.error("⚠️ Please enter your Groq API Key in the sidebar to continue.")
        else:
            with st.spinner("Extracting text and generating summary... Please wait ⏳"):
                time.sleep(1) 
                
                document_text = extract_text_from_pdf(uploaded_file)
                
                if not document_text.strip():
                    st.error("❌ Could not extract text from the PDF. Make sure it's readable text, not an image.")
                else:
                    if len(document_text) > 25000:
                        document_text = document_text[:25000]
                        st.info("ℹ️ Document is very long. Summarizing the first portion to fit AI limits.")

                    summary_result = summarize_text(document_text, summary_length, ai_capability, saved_key)
                    
                    if summary_result.startswith("Error:"):
                        st.error(f"❌ An error occurred: {summary_result}")
                    else:
                        st.divider()
                        st.subheader("✨ Your Summary")
                        st.info(summary_result)