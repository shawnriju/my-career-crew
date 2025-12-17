# job_crew.py
from crewai import Crew, Task
from agents import JobAgents
import json
import logging
import re
import config
from prompts import JD_ANALYZER_PROMPT, RESUME_TAILOR_PROMPT, COVER_LETTER_PROMPT, ATS_CHECK_PROMPT


logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())

class JobApplicationCrew:
    """Coordinates the job application assistance process using multiple agents"""

    def __init__(self, model_name=config.DEFAULT_MODEL_NAME):
        job_agents = JobAgents(model_name=model_name)

        self.jd_analyzer = job_agents.jd_analyzer_agent()
        self.resume_tailor = job_agents.resume_tailor_agent()
        self.cover_letter_writer = job_agents.cover_letter_writer_agent()
        self.ats_checker = job_agents.ats_agent()


    def _extract_task_text(self, task) -> str:
        """
        Safely extract human readable string from a Task object's output.
        Handles common attributes and falls back to regex extraction when the object
        stringifies to something like: description="..." result="...".
        """
        out = getattr(task, "output", None)
        if out is None:
            return ""

        # 1) If the output itself is a plain string, return it (trim)
        if isinstance(out, str):
            s = out.strip()
            # try to extract result="..."/result: ... patterns if present
            m = re.search(r'result\s*=\s*"(.+)"', s, re.DOTALL)
            if m:
                return m.group(1).strip()
            return s

        # 2) If it's a dict-like object or has json_dict
        if hasattr(out, "json_dict") and out.json_dict:
            try:
                jd = out.json_dict
                # prefer obvious keys
                for key in ("result", "output", "text", "answer"):
                    if key in jd and jd[key]:
                        return str(jd[key]).strip()
                return json.dumps(jd, indent=2, ensure_ascii=False)
            except Exception:
                pass

        # 3) Pydantic or model-like object
        if hasattr(out, "dict"):
            try:
                d = out.dict()
                for key in ("result", "output", "text", "answer"):
                    if key in d and d[key]:
                        return str(d[key]).strip()
            except Exception:
                pass

        # 4) Try common attributes
        for attr in ("result", "answer", "raw", "raw_output", "output_text", "text", "content"):
            if hasattr(out, attr):
                val = getattr(out, attr)
                if val:
                    return str(val).strip()

        # 5) If there's a messages list, join the contents
        if hasattr(out, "messages") and out.messages:
            try:
                msgs = []
                for m in out.messages:
                    c = getattr(m, "content", None) or getattr(m, "text", None) or str(m)
                    if c:
                        msgs.append(str(c).strip())
                if msgs:
                    return "\n\n".join(msgs)
            except Exception:
                pass

        # 6) Last resort: try to stringify and regex-extract the result field
        try:
            s = str(out)
            m = re.search(r'result\s*=\s*"(.*?)"', s, re.DOTALL)
            if m:
                return m.group(1).strip()
            # fallback: remove the description=... prefix if present
            s = re.sub(r'description=".*?"', '', s, flags=re.DOTALL).strip()
            return s
        except Exception:
            return ""


    def run(self, job_description: str, resume_text: str) -> tuple[str, str, str, int]:
        """
        Execute the full job application workflow.

        Args:
            job_description: The job posting text
            resume_text: The original resume text (string)

        Returns:
            tuple: (tailored_resume, cover_letter, ats_feedback, ats_score)
        """
        # Create tasks for each step in the process
        analyze_task = Task(
            description=JD_ANALYZER_PROMPT.format(job_description=job_description),
            agent=self.jd_analyzer
        )

        tailor_task = Task(
            description=RESUME_TAILOR_PROMPT.format(resume_text=resume_text),
            agent=self.resume_tailor,
            dependencies=[analyze_task]
        )

        cover_letter_task = Task(
            description=COVER_LETTER_PROMPT, # Contains no formatting vars, just instructions to use context
            agent=self.cover_letter_writer,
            dependencies=[analyze_task, tailor_task]
        )

        # Create and run the crew
        crew = Crew(
            agents=[self.jd_analyzer, self.resume_tailor, self.cover_letter_writer],
            tasks=[analyze_task, tailor_task, cover_letter_task],
            verbose=False
        )

        # kickoff returns a CrewOutput (and populates task.output)
        crew_output = crew.kickoff()

        # DEBUG: optional — log the crew output summary (uncomment for local debugging)
        try:
            logger.info("Crew kickoff completed. CrewOutput summary: raw=%s, json=%s, tasks=%s",
                        getattr(crew_output, "raw", None),
                        getattr(crew_output, "json_dict", None),
                        getattr(crew_output, "tasks_output", None))
        except Exception:
            pass

        # Extract results from the Task output objects using our helper
        tailored_resume = self._extract_task_text(tailor_task)
        cover_letter = self._extract_task_text(cover_letter_task)

        ats_task = Task(
            description=ATS_CHECK_PROMPT.format(
                job_description=job_description,
                tailored_resume=tailored_resume
            ),
            agent=self.ats_checker
        )

        ats_crew = Crew(
            agents=[self.ats_checker],
            tasks=[ats_task],
            verbose=False
        )

        ats_crew.kickoff()
        raw_ats_output = self._extract_task_text(ats_task)
        
        # Parse score and feedback
        ats_score = 0
        ats_feedback = raw_ats_output
        
        # Try to find "ATS Score: <number>"
        score_match = re.search(r"ATS Score:\s*(\d+)", raw_ats_output, re.IGNORECASE)
        if score_match:
            try:
                ats_score = int(score_match.group(1))
            except ValueError:
                ats_score = 0
            
            # Remove the score line from feedback to keep it clean
            ats_feedback = re.sub(r"ATS Score:\s*\d+\s*", "", raw_ats_output, flags=re.IGNORECASE).strip()
            # Remove "ATS Suggestions:" header if present
            ats_feedback = re.sub(r"ATS Suggestions:\s*", "", ats_feedback, flags=re.IGNORECASE).strip()

        # Fallback if empty: try to fetch from crew_output.tasks_output (index-based)
        if not tailored_resume or not cover_letter or not raw_ats_output:
            tasks_out = getattr(crew_output, "tasks_output", None) or []
            try:
                if tasks_out:
                    # tasks_out elements may be TaskOutput objects or simple values
                    if not tailored_resume and len(tasks_out) >= 2:
                        tailored_resume = str(tasks_out[1])
                    if not cover_letter and len(tasks_out) >= 3:
                        cover_letter = str(tasks_out[2])
                    if not raw_ats_output and len(tasks_out) >= 4:
                        # Assuming index 3 matches the ATS task if strictly sequential
                        # But we ran ATS in a separate crew, so this fallback is less relevant for ATS
                        # unless we merged crews. We'll leave it for resume/CL fallbacks.
                        pass
            except Exception:
                pass

        # Ensure we return strings (never None)
        tailored_resume = tailored_resume or ""
        cover_letter = cover_letter or ""
        ats_feedback = ats_feedback or ""

        return tailored_resume, cover_letter, ats_feedback, ats_score
