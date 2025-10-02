
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Dict, List, Any, Optional
import json, os, uuid

ISO = "%Y-%m-%dT%H:%M:%SZ"

def _now() -> str:
    return datetime.utcnow().strftime(ISO)

@dataclass
class Provenance:
    source: str
    action: str
    ts: str = field(default_factory=_now)
    run_id: str = ""

@dataclass
class LeadTouch:
    lead_id: str
    email: Optional[str] = None
    events: List[Dict[str, Any]] = field(default_factory=list)
    provenance: Dict[str, Any] = field(default_factory=dict)

@dataclass
class SalesNote:
    owner: str
    stage: str
    notes: str
    score: Optional[float] = None
    provenance: Dict[str, Any] = field(default_factory=dict)

@dataclass
class CSHealth:
    onboarding_state: str
    usage_summary: Dict[str, Any] = field(default_factory=dict)
    risk: Optional[str] = None
    next_best_action: Optional[str] = None
    provenance: Dict[str, Any] = field(default_factory=dict)

@dataclass
class AccountMemory:
    account_id: str
    aliases: Dict[str, List[str]] = field(default_factory=lambda: {"lead_ids": [], "emails": []})
    firmographics: Dict[str, Any] = field(default_factory=dict)
    marketing: List[LeadTouch] = field(default_factory=list)
    sales: List[SalesNote] = field(default_factory=list)
    cs: List[CSHealth] = field(default_factory=list)
    timeline: List[Dict[str, Any]] = field(default_factory=list)
    last_updated: str = field(default_factory=_now)

    def append_timeline(self, kind: str, data: Dict[str, Any], prov: Provenance):
        self.timeline.append({
            "ts": prov.ts, "kind": kind, "data": data,
            "source": prov.source, "action": prov.action, "run_id": prov.run_id
        })
        self.last_updated = _now()

class MemoryStore:
    def __init__(self, path:str = "data/shared_memory.json"):
        self.path = path
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        if os.path.exists(self.path):
            with open(self.path, "r") as f:
                try:
                    self.db = json.load(f)
                except Exception:
                    self.db = {}
        else:
            self.db = {}

    def _save(self):
        with open(self.path, "w") as f:
            json.dump(self.db, f, indent=2)

    def upsert(self, account: AccountMemory):
        self.db[account.account_id] = asdict(account)
        self._save()

    def get(self, account_id: str) -> Optional[AccountMemory]:
        raw = self.db.get(account_id)
        if not raw:
            return None
        acc = AccountMemory(account_id=raw["account_id"])
        acc.aliases = raw.get("aliases", {"lead_ids": [], "emails": []})
        acc.firmographics = raw.get("firmographics", {})
        acc.marketing = [LeadTouch(**lt) for lt in raw.get("marketing", [])]
        acc.sales = [SalesNote(**sn) for sn in raw.get("sales", [])]
        acc.cs = [CSHealth(**ch) for ch in raw.get("cs", [])]
        acc.timeline = raw.get("timeline", [])
        acc.last_updated = raw.get("last_updated", _now())
        return acc

    def get_or_create(self, account_id: str) -> AccountMemory:
        acc = self.get(account_id)
        return acc or AccountMemory(account_id=account_id)

def new_run_id() -> str:
    return str(uuid.uuid4())[:8]
