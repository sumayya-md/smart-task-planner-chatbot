# backend/planner.py
import os
import json
import re
import openai
from typing import Optional

# Use environment variable for API key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY

PROMPT_TEMPLATE = '''You are an AI assistant that breaks down a **goal** into an actionable project plan.

Output MUST be valid JSON and follow this schema exactly:
{
  "tasks": [
    {
      "id": "T1",
      "title": "Short task title",
      "description": "Detailed description of the task",
      "estimated_days": 1,
      "start_day": 1,
      "end_day": 1,
      "depends_on": []
    }
  ]
}

Now analyze the following goal and produce a plan that fits inside {deadline_days} days if provided, otherwise assume a reasonable timeline. Use sequential id labels: T1, T2, ...

Goal: "{goal}"
Deadline: {deadline_days if deadline_days else 'not specified'}

Return JSON only — do not include any explanatory text.
'''

def call_openai_chat(prompt: str, model: str = "gpt-3.5-turbo") -> str:
    """Calls OpenAI ChatCompletion API and returns raw text response."""
    if not openai.api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable is not set.")
    resp = openai.ChatCompletion.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=700,
        temperature=0.2,
    )
    return resp["choices"][0]["message"]["content"].strip()


def safe_json_load(raw: str) -> dict:
    """Safely extract JSON from raw string returned by OpenAI."""
    match = re.search(r'{.*}', raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON after extraction: {e}")
    raise ValueError("No JSON found in model output.")


def generate_plan_from_goal(goal: str, deadline_days: Optional[int] = None) -> dict:
    """
    Generates a task plan from a given goal.
    Returns goal-specific fallback plans if OpenAI fails.
    """
    # Try calling OpenAI first
    try:
        prompt = PROMPT_TEMPLATE.format(
            goal=goal.replace('"', '\\"'),
            deadline_days=str(deadline_days) if deadline_days is not None else "null"
        )
        raw = call_openai_chat(prompt)
        return json.loads(raw)
    except Exception as e:
        print("⚠️ OpenAI call failed, using goal-based fallback plan:", e)

        # Goal-based fallback plans
        goal_lower = goal.lower()
        
        if "chatbot" in goal_lower:
            tasks = [
                {"id":"T1","title":"Define chatbot scope","description":"Decide use cases & features","estimated_days":1,"start_day":1,"end_day":1,"depends_on":[]},
                {"id":"T2","title":"Collect dataset","description":"Prepare questions and intents","estimated_days":1,"start_day":2,"end_day":2,"depends_on":["T1"]},
                {"id":"T3","title":"Train NLP model","description":"Build intent classifier","estimated_days":2,"start_day":3,"end_day":4,"depends_on":["T2"]},
                {"id":"T4","title":"Build backend API","description":"Develop API endpoints","estimated_days":1,"start_day":5,"end_day":5,"depends_on":["T3"]},
                {"id":"T5","title":"Design frontend UI","description":"Create interface in Streamlit","estimated_days":1,"start_day":6,"end_day":6,"depends_on":["T4"]},
                {"id":"T6","title":"Test & deploy","description":"End-to-end testing & deployment","estimated_days":1,"start_day":7,"end_day":7,"depends_on":["T5"]}
            ]
        elif "workshop" in goal_lower:
            tasks = [
                {"id":"T1","title":"Plan workshop agenda","description":"Decide topics & schedule","estimated_days":1,"start_day":1,"end_day":1,"depends_on":[]},
                {"id":"T2","title":"Invite speakers","description":"Send invitations & confirm","estimated_days":1,"start_day":2,"end_day":2,"depends_on":["T1"]},
                {"id":"T3","title":"Prepare materials","description":"Slides, documents, exercises","estimated_days":2,"start_day":3,"end_day":4,"depends_on":["T2"]},
                {"id":"T4","title":"Set up platform","description":"Prepare Zoom/Teams/streaming","estimated_days":1,"start_day":5,"end_day":5,"depends_on":["T3"]},
                {"id":"T5","title":"Conduct rehearsal","description":"Dry run with speakers","estimated_days":1,"start_day":6,"end_day":6,"depends_on":["T4"]},
                {"id":"T6","title":"Host workshop","description":"Run the event and collect feedback","estimated_days":1,"start_day":7,"end_day":7,"depends_on":["T5"]}
            ]
        else:
            # Generic fallback for any other goal
            tasks = [
                {"id":"T1","title":"Define project scope","description":"Decide objectives & deliverables","estimated_days":1,"start_day":1,"end_day":1,"depends_on":[]},
                {"id":"T2","title":"Collect resources","description":"Gather data, tools, or inputs","estimated_days":1,"start_day":2,"end_day":2,"depends_on":["T1"]},
                {"id":"T3","title":"Develop core functionality","description":"Implement main features","estimated_days":2,"start_day":3,"end_day":4,"depends_on":["T2"]},
                {"id":"T4","title":"Build interface / frontend","description":"Create UI or dashboard","estimated_days":1,"start_day":5,"end_day":5,"depends_on":["T3"]},
                {"id":"T5","title":"Testing & QA","description":"Test and fix issues","estimated_days":1,"start_day":6,"end_day":6,"depends_on":["T4"]},
                {"id":"T6","title":"Deployment / Delivery","description":"Deliver final project","estimated_days":1,"start_day":7,"end_day":7,"depends_on":["T5"]}
            ]

        return {"tasks": tasks}


    try:
        raw = call_openai_chat(prompt, model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"))
        print("🔹 Raw OpenAI response:", raw)  # <-- debug: see exact output
        plan_json = safe_json_load(raw)
        return plan_json
    except Exception as e:
        print("⚠️ OpenAI call failed or invalid JSON, using fallback plan:", e)
        return fallback_plan
