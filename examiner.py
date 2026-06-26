"""
Examiner - the prompt that grades prompts.
YOU BUILD THIS: the examiner prompt, the grading call, and verdict parsing.

The examiner is a master-class prompt that encodes every Day-2 principle:
  - Role: strict-but-fair prompt-engineering examiner
  - Scope: judge ONLY the current level's principles
  - Evidence: quote the exact weak phrase for every failed principle
  - Coaching, not curing: one pointed question per gap, never an example fix
  - Reasoning: think step by step before the JSON verdict
  - Structured output: return the schema so app.py can render the panel
"""

import json
import re
from runner import run_examiner
from levels import get_level, get_principles_text


def build_examiner_prompt(level_id: int, student_prompt: str, sample_input: str, live_output: str) -> str:
    """
    Build the full examiner prompt that will grade the student's prompt.

    The prompt includes:
    - The examiner's role and rules
    - The level's principles to judge against
    - The student's prompt
    - The live model output from running the student's prompt
    - Instructions for chain-of-thought reasoning and JSON output

    Args:
        level_id: The current level number (1-5).
        student_prompt: The prompt written by the student.
        sample_input: The level's sample input.
        live_output: The output from running the student's prompt on the sample input.

    Returns:
        A fully constructed prompt string ready to send to the judge model.
    """
    level = get_level(level_id)
    principles_text = get_principles_text(level_id)

    # List the principle names for the verdict
    principle_names = [p["name"] for p in level["principles"]]

    # Build the JSON template string safely
    principles_json_entries = []
    for pname in principle_names:
        entry = '{{ "name": "{0}", "pass": true, "weakness": "", "question": "" }}'.format(pname)
        principles_json_entries.append(entry)
    principles_json_template = ",\n        ".join(principles_json_entries)

    examiner_prompt_template = (
        "You are the Examiner: a strict but fair prompt-engineering assessor. "
        "Your ONLY job is to grade the STUDENT_PROMPT below against the specific principles for LEVEL {level_id}.\n\n"
        "LEVEL PRINCIPLES TO JUDGE:\n"
        "{principles_text}\n\n"
        "STUDENT_PROMPT:\n"
        "```\n"
        "{student_prompt}\n"
        "```\n\n"
        "SAMPLE INPUT (what the prompt was run on):\n"
        "```\n"
        "{sample_input}\n"
        "```\n\n"
        "LIVE MODEL OUTPUT (what the student's prompt produced):\n"
        "```\n"
        "{live_output}\n"
        "```\n\n"
        "RULES YOU MUST OBEY:\n"
        "1. Judge ONLY the principles listed above for Level {level_id}. Do NOT grade anything else.\n"
        "2. Judge against the principles in YOUR OWN words - be specific, never generic.\n"
        "3. For each principle that FAILS, quote the exact weak phrase from the student's prompt "
        "(or name what is missing). Be precise.\n"
        "4. For each failed principle, ask EXACTLY ONE pointed question that leads the student "
        "toward the fix. Do not ask multiple questions per gap.\n"
        "5. NEVER write, rewrite, or give an example of a corrected prompt. Diagnose only. "
        "Never show a fixed version.\n"
        "6. Think step by step inside <reasoning> tags first - analyze the student prompt against "
        "each principle, identify strengths and weaknesses.\n"
        "7. After your reasoning, output ONLY valid JSON - no markdown, no code fences, "
        "no explanation outside the JSON.\n\n"
        "The JSON must have this exact schema:\n"
        "{{\n"
        '    "level": {level_id},\n'
        '    "principles": [\n'
        "        {principles_json_template}\n"
        "    ],\n"
        '    "ran_ok": true,\n'
        '    "verdict": "revise" or "pass"\n'
        "}}\n\n"
        'IMPORTANT: Set "verdict" to "pass" ONLY if ALL principles pass (pass=true for every principle). '
        'Otherwise set it to "revise".\n'
        "Output ONLY the JSON object, nothing else."
    )

    examiner_prompt = examiner_prompt_template.format(
        level_id=level_id,
        principles_text=principles_text,
        student_prompt=student_prompt,
        sample_input=sample_input,
        live_output=live_output,
        principles_json_template=principles_json_template
    )

    return examiner_prompt


def parse_verdict(raw_response: str) -> dict:
    """
    Parse the examiner's JSON verdict from its raw response.

    Handles cases where the model wraps JSON in markdown code fences
    or includes extra text.

    Args:
        raw_response: The raw text response from the examiner model.

    Returns:
        A dictionary with the parsed verdict, or a default error verdict.
    """
    # Try to find JSON in the response
    json_str = raw_response.strip()

    # First, try to extract from markdown code blocks
    json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', raw_response, re.DOTALL)
    if json_match:
        json_str = json_match.group(1)
    else:
        # Find the outermost JSON object
        depth = 0
        start = -1
        for i, ch in enumerate(raw_response):
            if ch == '{':
                if start == -1:
                    start = i
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0 and start != -1:
                    json_str = raw_response[start:i + 1]
                    break

    try:
        verdict = json.loads(json_str)
        # Validate required fields
        required_keys = ["level", "principles", "ran_ok", "verdict"]
        for key in required_keys:
            if key not in verdict:
                raise ValueError("Missing required key: " + key)

        # Ensure principles list is present
        if not isinstance(verdict["principles"], list):
            raise ValueError("principles must be a list")

        return verdict

    except (json.JSONDecodeError, ValueError) as e:
        # Return a default error verdict
        return {
            "level": 0,
            "principles": [],
            "ran_ok": False,
            "verdict": "error",
            "error": "Failed to parse examiner verdict: " + str(e),
            "raw": raw_response[:1000]
        }


def grade_prompt(level_id: int, student_prompt: str, sample_input: str, live_output: str) -> dict:
    """
    Grade a student prompt using the examiner.

    This is the main entry point: builds the examiner prompt, runs it,
    and parses the verdict.

    Args:
        level_id: The current level number (1-5).
        student_prompt: The prompt written by the student.
        sample_input: The level's sample input.
        live_output: The output from running the student's prompt.

    Returns:
        A verdict dictionary with principles, pass/fail, etc.
    """
    examiner_prompt = build_examiner_prompt(
        level_id, student_prompt, sample_input, live_output
    )
    raw_response = run_examiner(examiner_prompt)
    verdict = parse_verdict(raw_response)

    # Store the raw response for debugging if needed
    verdict["_raw_examiner_response"] = raw_response

    return verdict


# Domain options for the app
DOMAINS = [
    "Customer Support",
    "Healthcare",
    "Legal",
    "Finance",
    "Education",
    "Technology",
    "E-commerce",
    "Human Resources",
    "Marketing",
    "Other"
]