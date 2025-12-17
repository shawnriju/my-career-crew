# Prompt Templates

JD_ANALYZER_PROMPT = """Analyze this job description and extract key requirements, 
skills, and responsibilities. Format your response as a structured list.

Job Description:
{job_description}
"""

RESUME_TAILOR_PROMPT = """
IMPORTANT ROLE OVERRIDE:
- The target role is defined by the JOB DESCRIPTION, not the original resume.
- If the job description is for a Product Manager role:
  - Rewrite the profile summary to target a Product Manager position.
  - Reframe technical experience to emphasize product ownership, requirements gathering,
    stakeholder communication, delivery coordination, and impact.
  - You MUST change role wording even if the original resume is for Software Engineering.
  - Do NOT preserve the original role title if it conflicts with the job description.

Using the job analysis and the original resume, create a 
tailored version that highlights relevant experience and skills. Maintain 
the same basic structure but modify content to better match the job requirements.

Original Resume:
{resume_text}

Use the analysis from the previous task to guide your modifications.
Return ONLY the final tailored resume text (no commentary, no analysis). 
Do NOT repeat the original resume.

IMPORTANT:
- The target role may be DIFFERENT from the candidate’s previous role.
- If the job description is for a another role, rewrite experience to emphasize skills/details for that role.
- Do NOT assume a Software Engineering role unless explicitly stated in the job description.
"""

COVER_LETTER_PROMPT = """
ROLE ENFORCEMENT:
- Use the job title EXACTLY as stated in the job description.
- Do NOT mention Software Engineer unless the job description explicitly says so.
- If the job description is for Product Manager, the opening sentence MUST say
  “I am applying for the Product Manager position”.

Using the job description and tailored resume, write a 
compelling cover letter. Focus on connecting the candidate's experience 
to the job requirements. Keep it professional but engaging.
Return ONLY the final cover letter text. 
Do NOT include the original resume or analysis.

IMPORTANT:
- Use the job title EXACTLY as stated in the job description.
- Do NOT reuse role titles from the original resume.
- If the job title is not explicitly stated, infer it from the job description.
"""

ATS_CHECK_PROMPT = """Check this TAILORED RESUME and JOB DESCRIPTION for ATS compatibility.

1. Assign an **ATS Score** from 0 to 100 based on how well the resume matches the job description and ATS best practices.
   - 90-100: Excellent match, perfectly optimized.
   - 70-89: Good match, minor improvements needed.
   - <70: Needs significant improvement.

2. Return a plain-text bulleted list of suggestions (each on its own line starting with "- "), focusing on:
   - missing keywords/phrases present in the Job Description,
   - format/structure issues that break parsing (e.g. tables, headers/footers, images),
   - problematic elements (fonts, special chars, lack of dates/locations),
   - quick actionable fixes to add to the resume (phrases or bullets to add).

Job Description:
{job_description}

Tailored Resume:
{tailored_resume}

**Output Format:**
ATS Score: [Score]
[Empty Line]
ATS Suggestions:
- [Suggestion 1]
- [Suggestion 2]
...
"""
