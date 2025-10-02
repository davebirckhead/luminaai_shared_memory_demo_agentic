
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
