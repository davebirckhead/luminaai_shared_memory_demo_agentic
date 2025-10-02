
from typing import Dict, Any
from llm import generate
from context import pack_context

def make_exec_summary(memory_snapshot: Dict[str, Any]) -> str:
    ctx = pack_context(memory_snapshot)
    system = "You write crisp executive summaries."
    prompt = f"""Create an executive summary for {ctx['company']['name']}.

Include:
- What they showed intent for (from marketing)
- Where sales qualification landed (stage + note)
- Current usage + immediate risks
- The 3 NBAs that unify all of the above
Keep to 6-8 sentences total.
"""
    return generate(system, prompt)
