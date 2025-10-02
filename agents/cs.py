
from typing import Dict, Any
from memory import MemoryStore, CSHealth, Provenance
from llm import generate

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
    system = "You are a CS lead summarizing onboarding signals and proposing actions."
    prompt = "Summarize onboarding status and generate next best actions based on usage and prior context."
    onboarding_summary = generate(system, "Summarize onboarding status; generate next best actions. " + prompt)
    return {"account_id": account_id, "onboarding_summary": onboarding_summary}
