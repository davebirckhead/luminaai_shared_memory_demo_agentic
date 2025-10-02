
from typing import Dict, Any

def pack_context(acc: Dict[str, Any]) -> Dict[str, Any]:
    touches = acc.get("marketing", [])
    top_intent = []
    for t in touches[-3:]:
        for e in t.get("events", []):
            if e.get("type") in {"page_view","signup","content_download","webinar_attend"}:
                top_intent.append(e)

    firmo = acc.get("firmographics", {})
    sales = acc.get("sales", [])
    stage = sales[-1]["stage"] if sales else "UNKNOWN"
    last_sales_note = sales[-1]["notes"] if sales else ""

    cs = acc.get("cs", [])
    usage = cs[-1]["usage_summary"] if cs else {}
    risk = cs[-1].get("risk") if cs else None
    nba  = cs[-1].get("next_best_action") if cs else None

    return {
        "company": {
            "name": firmo.get("company_name", "Unknown"),
            "domain": firmo.get("domain", ""),
            "industry": firmo.get("industry", ""),
            "employee_count": firmo.get("employee_count", None),
            "region": firmo.get("region", ""),
        },
        "stage": stage,
        "last_sales_note": last_sales_note,
        "top_intent_events": top_intent[-5:],
        "usage_summary": usage,
        "risk": risk,
        "cs_nba": nba,
    }
