
from typing import Dict, Any, List

def basic_checks(account: Dict[str, Any]) -> List[str]:
    issues = []
    if not account.get("firmographics"):
        issues.append("Missing firmographics after Sales step.")
    if not account.get("marketing"):
        issues.append("No marketing touches recorded.")
    sales_notes = account.get("sales", [])
    if not sales_notes:
        issues.append("No sales note present.")
    else:
        if sales_notes[-1].get("stage") not in {"MQL","SQL","SAO"}:
            issues.append("Sales stage must be one of MQL, SQL, SAO.")
    return issues

def memory_guardrails(acc: Dict[str, Any], retrieved_docs: list) -> list[str]:
    issues = []
    marketing_events = [e for t in acc.get("marketing", []) for e in t.get("events", [])]
    wants_enterprise = any(e.get("type")=="page_view" and "/enterprise" in e.get("path","") for e in marketing_events)
    sales_mentions_security = any("security" in s.get("notes","").lower() for s in acc.get("sales", []))
    doc_names = {r.get("doc",{}).get("name") for r in retrieved_docs if isinstance(r, dict)}

    if wants_enterprise and sales_mentions_security and "Security_Overview.pdf" not in doc_names:
        issues.append("Missing Security_Overview.pdf for enterprise + security interest.")

    return issues
