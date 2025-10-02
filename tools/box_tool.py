
from typing import List, Dict
DOCS = [
    {"name":"Security_Overview.pdf","tags":["security","enterprise","compliance"],"excerpt":"SOC2 Type II, encryption at rest, SSO/SAML, SCIM."},
    {"name":"Pricing_Tiers.md","tags":["pricing","enterprise"],"excerpt":"Pro, Team, Enterprise; annual terms; volume discounts."},
    {"name":"SLA_Draft.txt","tags":["sla","support"],"excerpt":"99.9% uptime target, priority response windows, credits."},
]
def search(query: str) -> List[Dict]:
    q = query.lower().split()
    results = []
    for d in DOCS:
        score = sum(1 for t in d["tags"] if t in q)
        if score or any(w in d["name"].lower() for w in q):
            results.append({"doc": d, "score": score})
    return sorted(results, key=lambda x: x["score"], reverse=True)
