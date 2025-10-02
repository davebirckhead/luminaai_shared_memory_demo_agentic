
from typing import Dict, Any
from llm import generate
from context import pack_context

def plan_workflow(user_goal: str, memory_snapshot: Dict[str, Any] | None = None) -> Dict[str, Any]:
    system = "You are a planning agent that decomposes GTM goals into executable steps with tools."
    classification = generate(system, f"Classify goal: {user_goal}. Output: goal_class=<value>.")
    rules = []
    if memory_snapshot:
        ctx = pack_context(memory_snapshot)
        if (ctx["company"].get("employee_count") or 0) < 50:
            rules.append("Prefer self-serve path; Sales optional.")
        if any(e.get("type")=="page_view" and "/pricing" in (e.get("path","")) for e in ctx["top_intent_events"]):
            rules.append("Retrieve pricing & SLA docs for AE.")
        if ctx.get("usage_summary"):
            rules.append("Skip basic discovery; propose pilot success metrics directly.")
    else:
        ctx = {}

    plan_text = generate(system, f"Create a multi-step plan for: {user_goal}. Context: {ctx}. Apply rules: {rules}")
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
