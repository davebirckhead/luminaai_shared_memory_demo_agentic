
from typing import Dict, Any
from memory import MemoryStore, SalesNote, Provenance
from identity import resolve_account_id
from llm import generate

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
    system = "You are an enterprise AE drafting clear, value-oriented emails."
    prompt = "Draft a discovery email for a lead interested in AI assistants for enterprise workflows. Include a short agenda and a 30-minute call ask."
    email_text = generate(system, "Draft a discovery email with agenda and CTA. " + prompt)
    store.upsert(acc)
    return {"account_id": account_id, "email_draft": email_text}
