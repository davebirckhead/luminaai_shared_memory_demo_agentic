
from typing import Dict, Any
from llm import generate
def make_exec_summary(memory_snapshot: Dict[str, Any]) -> str:
    system = "You write crisp executive summaries of GTM situations."
    prompt = "Summarize lead intent, sales qualification, CS health, and propose next-best-actions."
    return generate(system, "Generate next best actions and a brief exec summary based on stitched context. " + prompt)
