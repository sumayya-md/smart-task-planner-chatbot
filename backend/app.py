# backend/app.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from backend.planner import generate_plan_from_goal

import traceback

app = FastAPI(title="Smart Task Planner API")


class GoalIn(BaseModel):
    goal: str
    deadline_days: Optional[int] = None  # optional


@app.post("/generate_plan")
async def generate_plan(payload: GoalIn):
    goal = payload.goal.strip()
    days = payload.deadline_days

    if not goal:
        raise HTTPException(status_code=400, detail="Goal must not be empty")

    try:
        plan = generate_plan_from_goal(goal, days)
        return {"goal": goal, "deadline_days": days, "plan": plan}
    except Exception as e:
        traceback.print_exc()
        # minimal fallback response
        return {
            "goal": goal,
            "deadline_days": days,
            "plan": {
                "tasks": [
                    {
                        "id": "T1",
                        "title": "Fallback task",
                        "description": "Fallback plan because OpenAI failed",
                        "estimated_days": 1,
                        "start_day": 1,
                        "end_day": 1,
                        "depends_on": []
                    }
                ]
            }
        }

# Run with:
# uvicorn backend.app:app --reload --port 8000
