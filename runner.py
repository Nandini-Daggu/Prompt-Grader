"""
Runner — executes the student's prompt on the level's sample input using OpenRouter.
Provided scaffold — you may need to adjust the model or parameters.
"""

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


def get_client() -> OpenAI:
    """Create an OpenRouter-compatible OpenAI client."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY not found in .env file")
    
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
        default_headers={
            "HTTP-Referer": "https://prompt-doctor.app",
            "X-Title": "Prompt Doctor",
        }
    )


def run_prompt(student_prompt: str, sample_input: str, model: str = "openai/gpt-4o-mini") -> str:
    """
    Run the student's prompt on the sample input.
    
    Args:
        student_prompt: The prompt written by the student.
        sample_input: The level's sample input to feed into the prompt.
        model: The model to use for execution.
    
    Returns:
        The model's output as a string.
    """
    client = get_client()
    
    # Combine the student's prompt with the sample input
    full_prompt = f"{student_prompt}\n\nInput:\n{sample_input}"
    
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": full_prompt}
            ],
            temperature=0.3,
            max_tokens=2000,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"[Error running prompt: {str(e)}]"


def run_examiner(examiner_prompt: str, model: str = "openai/gpt-4o-mini") -> str:
    """
    Run the examiner prompt to grade a student's prompt.
    
    Args:
        examiner_prompt: The fully constructed examiner prompt (system + user content).
        model: The model to use for grading.
    
    Returns:
        The examiner's raw response text.
    """
    client = get_client()
    
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": examiner_prompt}
            ],
            temperature=0.1,  # Low temperature for consistent grading
            max_tokens=2000,
        )
        return response.choices[0].message.content
    except Exception as e:
        return json.dumps({
            "level": 0,
            "principles": [],
            "ran_ok": False,
            "verdict": "error",
            "error": str(e)
        })