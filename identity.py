
from typing import Optional, Dict

LEAD_TO_ACCOUNT: Dict[str, str] = {
    "lead_101": "acct_lumina_enterprise",
    "lead_102": "acct_lumina_enterprise",
    "lead_201": "acct_novant_ai",
}

def resolve_account_id(lead_id: str, email: Optional[str] = None) -> str:
    return LEAD_TO_ACCOUNT.get(lead_id, f"acct_{lead_id}")

def add_aliases(account, lead_id: str, email: Optional[str]):
    if lead_id and lead_id not in account.aliases["lead_ids"]:
        account.aliases["lead_ids"].append(lead_id)
    if email and email not in account.aliases["emails"]:
        account.aliases["emails"].append(email)
