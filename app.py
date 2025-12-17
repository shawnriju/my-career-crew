import streamlit as st
import os
from dotenv import load_dotenv
from document_processor import DocumentProcessor
from job_crew import JobApplicationCrew
import re


# Load environment variables
load_dotenv()

def clean_output(s: str) -> str:
    # collapse repeated newlines and trim
    return re.sub(r'\n{3,}', '\n\n', s).strip()

def normalize_resume_text(text: str) -> str:
    # Remove excessive newlines between words
    text = re.sub(r'\n(?=\w)', ' ', text)   # newline between words → space
    text = re.sub(r'\s{2,}', ' ', text)     # collapse extra spaces
    text = re.sub(r'\n{2,}', '\n\n', text)  # keep paragraph breaks
    return text.strip()

def main():
    if "last_run_id" not in st.session_state:
        st.session_state.last_run_id = 0

    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        st.error("Please set your OpenAI API key in the .env file")
        st.stop()

    st.title("🤖 AI Job Application Assistant")
    st.write("""
    Upload your resume and paste the job description to get:
    - A tailored resume matching the job requirements
    - A customized cover letter
    """)

    # File uploader for resume
    uploaded_file = st.file_uploader(
    "Upload your resume (PDF or DOCX)",
    type=['pdf', 'docx'],
    key=f"resume_{st.session_state.last_run_id}"
    )
    
    # Text area for job description
    job_description = st.text_area(
    "Paste the job description here",
    height=200,
    key=f"jd_{st.session_state.last_run_id}"
    )
    
    if st.button("Generate Application Materials"):
        st.session_state.last_run_id += 1
        st.session_state.pop("tailored_resume_text", None)
        st.session_state.pop("cover_letter_text", None)
        st.session_state.pop("ats_feedback_text", None)
        st.session_state.pop("ats_score", None)

        if not uploaded_file or not job_description:
            st.error("Please upload a resume and paste a job description.")
        else:
            with st.spinner("Processing your application materials..."):
                try:
                # Process the resume and extract the plain resume text
                    resume_result = DocumentProcessor.process_resume(uploaded_file)

                    # resume_result can be dict or str depending on implementation — prefer 'text' key
                    if isinstance(resume_result, dict):
                        resume_text = resume_result.get("text") or resume_result.get("resume_text") or ""
                        
                    else:
                        resume_text = str(resume_result or "")
                        
                    resume_text = normalize_resume_text(resume_text)
                    
                    if not resume_text.strip():
                        st.error("Error processing the resume. The extracted resume text is empty. Please check the file format.")
                        st.stop()
                    
                    # st.write("DEBUG job_description len:", len(job_description))
                    # st.write("DEBUG resume_text type:", type(resume_text))
                    # # If process_resume returns dict, show keys:
                    # if isinstance(resume_text, dict):
                    #     st.write("DEBUG resume_text keys:", list(resume_text.keys()))
                    #     st.write("DEBUG sample text length:", len(resume_text.get('text','')))

                    # Initialize and run the crew
                    crew = JobApplicationCrew()
                    tailored_resume, cover_letter, ats_feedback, ats_score = crew.run(job_description, resume_text)
                    
                    #Clean up outputs
                    tailored_resume = clean_output(tailored_resume)
                    cover_letter = clean_output(cover_letter)
                    
                    # Display results in expandable sections
                    with st.expander("📄 Tailored Resume", expanded=True):
                        st.text_area("", tailored_resume, height=400, key="tailored_resume_text")
                        st.download_button(
                            "Download Resume",
                            tailored_resume,
                            "tailored_resume.txt",
                            "text/plain"
                        )
                    
                    with st.expander("✉️ Cover Letter", expanded=True):
                        st.text_area("", cover_letter, height=400, key="cover_letter_text")
                        st.download_button(
                            "Download Cover Letter",
                            cover_letter,
                            "cover_letter.txt",
                            "text/plain"
                        )

                    with st.expander("⚙️ ATS Analysis", expanded=True):
                        col1, col2 = st.columns([1, 3])
                        with col1:
                            st.metric("ATS Score", f"{ats_score}/100")
                        with col2:
                            if ats_score >= 90:
                                st.success("Excellent Match!")
                            elif ats_score >= 70:
                                st.warning("Good Match - minor improvements needed.")
                            else:
                                st.error("Needs Improvement.")
                        
                        if ats_feedback and ats_feedback.strip():
                            st.markdown("### Suggestions for Improvement")
                            st.markdown(ats_feedback)
                        else:
                            st.write("No specific feedback provided.")
                        
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")
    
    st.divider()
    st.markdown("""
    ### 📝 Notes:
    - Make sure your resume is in PDF or DOCX format
    - The job description should be detailed for better results
    - Processing may take a few minutes
    """)

if __name__ == "__main__":
    main() 