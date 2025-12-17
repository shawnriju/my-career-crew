from crewai import Agent
from langchain_openai import ChatOpenAI
import config

class JobAgents:
    def __init__(self, model_name=config.DEFAULT_MODEL_NAME):
        self.llm = ChatOpenAI(
            model_name=model_name,
            temperature=config.TEMPERATURE_CREATIVE
        )

    def jd_analyzer_agent(self) -> Agent:
        """
        Creates an agent that analyzes job descriptions to extract key information.
        This agent identifies required skills, responsibilities, and qualifications.
        """
        return Agent(
            role='Job Description Analyzer',
            goal='Thoroughly analyze job descriptions to extract key requirements and responsibilities',
            backstory="""You are an expert at analyzing job descriptions and identifying 
            key skills, responsibilities, and qualifications. You have years of experience 
            in HR and recruitment.""",
            tools=[],
            llm=self.llm,
            verbose=True
        )

    def resume_tailor_agent(self) -> Agent:
        """
        Creates an agent that customizes resumes based on job requirements.
        This agent modifies the resume to better match the job description.
        """
        return Agent(
            role='Resume Customization Expert',
            goal='Tailor resumes to perfectly match job requirements while maintaining authenticity',
            backstory="""You are a professional resume writer with extensive experience in 
            customizing resumes for different industries. You know how to highlight relevant 
            experience and skills.""",
            tools=[],
            llm=self.llm,
            verbose=True
        )

    def cover_letter_writer_agent(self) -> Agent:
        """
        Creates an agent that writes personalized cover letters.
        This agent uses the job description and tailored resume to create compelling cover letters.
        """
        return Agent(
            role='Cover Letter Writer',
            goal='Write compelling, personalized cover letters that connect resume qualifications to job requirements',
            backstory="""You are an accomplished writer specializing in cover letters. 
            You know how to craft engaging narratives that showcase a candidate's fit 
            for a role.""",
            tools=[],
            llm=self.llm,
            verbose=True
        ) 

    def ats_agent(self) -> Agent:
        """
        Agent that checks resume for ATS compatibility and suggests missing keywords/formatting
        and things to add so an ATS will rank the resume higher for the job description.
        Returns a plain-text bulleted list of suggestions.
        """
        return Agent(
            role='ATS Compatibility Checker',
            goal='Analyze a job description and a resume to identify ATS compatibility issues and recommended additions or formatting changes',
            backstory=(
                "You are an expert in Applicant Tracking Systems (ATS) and resume optimisation. "
                "You know what keywords, section headings, formatting and structures help resumes get parsed correctly and ranked higher."
            ),
            tools=[],
            llm=ChatOpenAI(
                model_name=config.ATS_MODEL_NAME, 
                temperature=config.TEMPERATURE_PRECISE
            ),
            verbose=True
    )