# AI Job Application Assistant 🤖

An intelligent application that helps job seekers tailor their resumes and create compelling cover letters using AI agents powered by CrewAI and LangChain.

## Features

- 📊 Analyzes job descriptions to extract key requirements and skills
- 📝 Tailors resumes to match job requirements while maintaining authenticity
- ✉️ Generates customized cover letters
- 💯 **ATS Scoring**: Evaluates your resume against the job description with a 0-100 score and actionable feedback.
- 📄 Supports PDF and DOCX resume formats
- 🎯 Uses multiple AI agents working together for optimal results

## Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd job_application_assistant
```

2. Create and activate a Conda environment:
```bash
# Create a new environment named 'job-assistant' with Python 3.10
conda create -n job-assistant python=3.10
# Activate the environment
conda activate job-assistant
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the project root and add your OpenAI API key:
```
OPENAI_API_KEY=your_api_key_here
```

## Usage

1. Start the Streamlit app:
```bash
streamlit run app.py
```

2. Open your web browser and navigate to the displayed URL (typically http://localhost:8501)

3. Upload your resume (PDF or DOCX format)

4. Paste the job description

5. Click "Generate Application Materials"

6. View your **ATS Score**, tailored resume, and cover letter!

## Testing

Run unit tests to verify the application logic:
```bash
python -m unittest discover tests
```

## Project Structure

- `app.py`: Streamlit frontend application
- `agents.py`: Defines the AI agents
- `job_crew.py`: Coordinates the workflow and ATS scoring
- `document_processor.py`: Handles document parsing
- `config.py`: Configuration settings
- `prompts.py`: centralized prompts

## Notes

- The application uses `gpt-4o-mini` by default (configurable in `config.py` or `.env`).
- Processing may take a few minutes depending on the length of the resume and job description.
- The quality of the output depends on the detail provided in both the resume and job description.

## Requirements

- Anaconda or Miniconda installed
- Python 3.10+
- OpenAI API key
- See `requirements.txt` for full list of dependencies

## Environment Management

To deactivate the Conda environment when you're done:
```bash
conda deactivate
```

To remove the environment if needed:
```bash
conda remove --name job-assistant --all
``` 