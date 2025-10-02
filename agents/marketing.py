
from typing import List, Dict, Any
from memory import MemoryStore, LeadTouch, Provenance
from identity import resolve_account_id, add_aliases

def ingest_marketing_touch(store: MemoryStore, *, lead_id: str, email: str, events: List[Dict[str, Any]], run_id: str) -> str:
    account_id = resolve_account_id(lead_id, email)
    acc = store.get_or_create(account_id)
    prov = Provenance(source="marketing_agent", action="ingest_touch", run_id=run_id)
    lt = LeadTouch(lead_id=lead_id, email=email, events=events, provenance=vars(prov))
    add_aliases(acc, lead_id, email)
    acc.marketing.append(lt)
    if "@" in email and not acc.firmographics.get("domain"):
        acc.firmographics["domain"] = email.split("@")[-1]
        acc.firmographics.setdefault("company_name", "LuminaAI (Prospect)")
    acc.append_timeline(kind="marketing_touch", data={"lead_id": lead_id, "n_events": len(events)}, prov=prov)
    store.upsert(acc)
    return account_id
