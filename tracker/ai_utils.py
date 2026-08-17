"""
AI service wrapper using Google Gemini API.
Features:
1. analyze_job_description
2. match_resume_to_job
3. generate_interview_questions
"""

import json
import logging
from django.conf import settings
logger = logging.getLogger(__name__)
try:
    from google import genai
except ImportError:
    genai = None

MODEL_NAME = "gemini-3.6-flash"

def _get_client():
    """Create and return the Gemini client."""
    if genai is None:
        raise RuntimeError(
            "The 'google-genai' package is not installed. "
            "Run: pip install google-genai"
        )
    if not settings.GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to your .env file."
        )
    return genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

def _call_gemini_json(prompt: str) -> dict:
    """Send prompt to Gemini and safely parse JSON response."""

    client = _get_client()
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )
    raw_text = response.text.strip()
    
    cleaned = raw_text.strip()

    if cleaned.startswith("```"):
        cleaned = cleaned.removeprefix("```json")
        cleaned = cleaned.removeprefix("```")
        cleaned = cleaned.removesuffix("```")

    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)

    except json.JSONDecodeError:
        logger.warning(
            "Gemini did not return valid JSON: %s",
            raw_text[:300]
        )
        return {"raw_response": raw_text}

def analyze_job_description(job_description: str) -> dict:
    """Return structured analysis of a job description."""

    if not job_description or not job_description.strip():
        return {
            "error": "No job description text was provided to analyze."
        }
    prompt = f"""
You are an expert career coach.
Analyze the following job description.
Return ONLY valid JSON.
Use exactly these keys:
"summary":
A 2-3 sentence plain-English summary of the role.
"required_skills":
A string containing bullet points.
Each bullet must start with "- ".
"required_experience":
A short description of the experience level or years required.
"important_technologies":
A string containing bullet points of tools, languages,
frameworks, and technologies.
"interview_prep":
A string containing 4-6 concrete interview preparation tips.
Each bullet must start with "- ".
Job Description:
{job_description[:6000]}
"""
    try:
        data = _call_gemini_json(prompt)

    except Exception as exc:
        logger.exception(
            "AI job description analysis failed"
        )
        return {"error": str(exc)}

    return {
        "summary": data.get(
            "summary",
            data.get("raw_response", "")
        ),
        "required_skills": data.get(
            "required_skills",
            ""
        ),
        "required_experience": data.get(
            "required_experience",
            ""
        ),
        "important_technologies": data.get(
            "important_technologies",
            ""
        ),
        "interview_prep": data.get(
            "interview_prep",
            ""
        ),
    }


def match_resume_to_job(
    job_description: str,
    resume_text: str
) -> str:
    """Compare resume with job description."""
    if not job_description.strip() or not resume_text.strip():
        return (
            "Both a job description and resume text "
            "are required for match analysis."
        )
    prompt = f"""
You are an expert technical recruiter.
Compare the following resume with the job description.
Return ONLY valid JSON.
Use exactly one key:
"match_analysis"
The value must contain:
Match Score: XX/100
Matching Strengths:
- strength 1
- strength 2
- strength 3
Missing Skills / Gaps:
- gap 1
- gap 2
- gap 3
Job Description:
{job_description[:4000]}
Resume:
{resume_text[:4000]}
"""
    try:
        data = _call_gemini_json(prompt)

    except Exception as exc:
        logger.exception(
            "AI match analysis failed"
        )
        return f"Error running match analysis: {exc}"

    return data.get(
        "match_analysis",
        data.get("raw_response", "")
    )

def generate_interview_questions(
    job_description: str
) -> str:
    """Generate interview questions."""

    if not job_description.strip():
        return (
            "A job description is required "
            "to generate interview questions."
        )

    prompt = f"""
You are an expert interview coach.
Based on the job description below, generate
8-10 likely interview questions.
Include both:
- Technical questions
- Behavioral questions
Return ONLY valid JSON.
Use exactly one key:
"interview_questions"
The value must be a string where each question
starts with "- " and is on a new line.
Job Description:
{job_description[:4000]}
"""
    try:
        data = _call_gemini_json(prompt)

    except Exception as exc:
        logger.exception(
            "AI interview question generation failed"
        )
        return f"Error generating interview questions: {exc}"

    return data.get(
        "interview_questions",
        data.get("raw_response", "")
    )