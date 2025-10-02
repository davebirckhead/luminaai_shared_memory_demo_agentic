
from typing import Dict, Any
from llm import generate

def plan_workflow(user_goal: str) -> Dict[str, Any]:
    system = "You are a planning agent that decomposes GTM goals into executable steps with tools."
    classification = generate(system, f"Classify goal: {user_goal}. Output: goal_class=<value>.")
    plan_text = generate(system, f"Create a multi-step plan for: {user_goal}. Include reasons and specify agents and tools. Also explicitly 'create a multi-step plan'.")
    return {
        "classification": classification,
        "plan": plan_text,
        "steps": [
            {"id":"step1","agent":"marketing_agent","action":"ingest_touch"},
            {"id":"step2","agent":"sales_agent","action":"qualify_and_email"},
            {"id":"step3","agent":"tools","action":"retrieve_docs"},
            {"id":"step4","agent":"cs_agent","action":"onboarding_health"},
            {"id":"step5","agent":"coordinator","action":"compile_summary"},
        ]
    }
