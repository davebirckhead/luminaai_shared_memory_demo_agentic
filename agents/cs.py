
from typing import Dict, Any
from dataclasses import asdict
from memory import MemoryStore, CSHealth, Provenance
from llm import generate
from context import pack_context

def update_onboarding_and_health(store: MemoryStore, *, account_id: str, usage_summary: Dict, risk: str, nba: str, run_id: str) -> Dict[str, Any]:
    acc = store.get_or_create(account_id)
    prov = Provenance(source="cs_agent", action="health_check", run_id=run_id)
    ch = CSHealth(onboarding_state="in_progress", usage_summary=usage_summary, risk=risk, next_best_action=nba, provenance=vars(prov))
    acc.cs.append(ch)

    seen_marketing = sum(len(m.events) for m in acc.marketing)
    seen_sales = len(acc.sales)
    acc.append_timeline(kind="cs_health_update",
                        data={"risk": risk, "next_best_action": nba, "seen_marketing_touches": seen_marketing, "seen_sales_notes": seen_sales},
                        prov=prov)
    store.upsert(acc)

    ctx = pack_context(asdict(acc))
    system = "You are a CS lead. Summarize onboarding and propose precise next actions."
    prompt = f"""Summarize onboarding for {ctx['company']['name']} and propose next best actions.

Signals:
- Marketing intent: {ctx['top_intent_events']}
- Sales context: stage={ctx['stage']}; last_note="{ctx['last_sales_note']}"
- Product usage: {ctx['usage_summary']}
- Known risk: {ctx['risk']}

Guidelines:
- If intent shows 'enterprise workflows' and Sales flagged security, recommend SSO/SAML first.
- Tie actions to adoption levers visible in usage.
- Output 1 paragraph summary + 3 bullets NBAs.
"""
    onboarding_summary = generate(system, prompt)
    return {"account_id": account_id, "onboarding_summary": onboarding_summary}
