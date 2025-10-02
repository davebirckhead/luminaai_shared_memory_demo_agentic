
from typing import Dict, Any
from dataclasses import asdict
from memory import MemoryStore, SalesNote, Provenance
from identity import resolve_account_id
from llm import generate
from context import pack_context

def enrich_and_qualify(store: MemoryStore, *, lead_id: str, owner: str, stage: str, notes: str, score: float, firmographics: Dict, run_id: str) -> Dict[str, Any]:
    account_id = resolve_account_id(lead_id)
    acc = store.get_or_create(account_id)
    for k, v in firmographics.items():
        if v and (k not in acc.firmographics or not acc.firmographics[k]):
            acc.firmographics[k] = v
    prov = Provenance(source="sales_agent", action="qualify", run_id=run_id)
    sn = SalesNote(owner=owner, stage=stage, notes=notes, score=score, provenance=vars(prov))
    acc.sales.append(sn)
    acc.append_timeline(kind="sales_qualification", data={"owner": owner, "stage": stage, "score": score}, prov=prov)

    ctx = pack_context(asdict(acc))
    system = "You are an enterprise AE. Be concise, consultative, and specific."
    prompt = f"""Draft a discovery email for {ctx['company']['name']} ({ctx['company']['industry']}, {ctx['company']['employee_count']} employees).
Lead signals to reference (paraphrase naturally):
{ctx['top_intent_events']}

Current stage: {ctx['stage']}
Last internal note: {ctx['last_sales_note']}

Requirements:
- 3-sentence opener tied to their signals
- 3-bullet agenda tailored to their role and likely workflow
- 1 concrete CTA (30-min call) with two time options
- Professional but warm; avoid jargon and fluff.
"""
    email_text = generate(system, prompt)

    store.upsert(acc)
    return {"account_id": account_id, "email_draft": email_text}
