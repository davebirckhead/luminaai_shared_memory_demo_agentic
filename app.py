
import streamlit as st
import json
from pathlib import Path
from typing import Dict, Any

from memory import MemoryStore, new_run_id
from agents.marketing import ingest_marketing_touch
from agents.sales import enrich_and_qualify
from agents.cs import update_onboarding_and_health
from agents.planner import plan_workflow
from tools.box_tool import search as box_search
from agents.coordinator import make_exec_summary
from evals import basic_checks, memory_guardrails
from llm import USE_OPENAI
from context import pack_context

APP_TITLE = "LuminaAI — GTM Agent Demo (Context-Aware Agentic)"
DATA_PATH = Path("data")
STORE_FILE = DATA_PATH / "shared_memory.json"
SAMPLE_EVENTS_FILE = DATA_PATH / "sample_events.json"
LOGO_FILE = Path("assets") / "luminaai_logo.txt"

st.set_page_config(page_title="LuminaAI GTM Agents Demo", layout="wide")

def banner():
    try:
        logo = Path(LOGO_FILE).read_text()
        st.code(logo, language="text")
    except Exception:
        st.title(APP_TITLE)

def load_sample_events() -> Dict[str, Any]:
    return json.loads(SAMPLE_EVENTS_FILE.read_text())

def load_store() -> MemoryStore:
    return MemoryStore(str(STORE_FILE))

def reset_store():
    STORE_FILE.write_text(json.dumps({}, indent=2))

banner()
st.sidebar.header("Controls")
st.sidebar.caption("LLM: " + ("OpenAI" if USE_OPENAI else "Fallback (deterministic)"))

if st.sidebar.button("Reset store"):
    reset_store()
    st.sidebar.success("Store reset.")

run_id = st.sidebar.text_input("Run ID", value=new_run_id())
lead_choice = st.sidebar.selectbox("Choose a sample lead", ["lead_101", "lead_102", "lead_201"])
events_db = load_sample_events()
lead_email = events_db[lead_choice]["email"]
lead_events = events_db[lead_choice]["events"]

st.sidebar.write("**Lead email**:", lead_email)
st.sidebar.caption("Sample events will be used for the Marketing step.")

store = load_store()

# Planner
st.divider()
st.subheader("🧭 Planner")
user_goal = st.text_input("Goal", value="Convert lead to enterprise account, prep AE with docs, and set up a 2-week pilot.")
if st.button("Plan workflow"):
    snapshot = None
    try:
        db = json.loads(Path(STORE_FILE).read_text())
        snapshot = list(db.values())[0]
    except Exception:
        snapshot = None
    plan = plan_workflow(user_goal, memory_snapshot=snapshot)
    st.session_state["plan"] = plan
    st.success("Plan created.")
if "plan" in st.session_state:
    with st.expander("View plan & classification", expanded=False):
        st.code(st.session_state["plan"].get("classification",""), language="text")
        st.code(st.session_state["plan"].get("plan",""), language="text")

# Actions
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("1) Marketing — ingest touches"):
        acct = ingest_marketing_touch(store, lead_id=lead_choice, email=lead_email, events=lead_events, run_id=run_id)
        st.success(f"Marketing step complete. Account: {acct}")

with col2:
    if st.button("2) Sales — enrich & qualify + draft email"):
        out = enrich_and_qualify(store, lead_id=lead_choice, owner="AE: Jane Doe", stage="SQL",
                                 notes="Initiative: AI assistant for enterprise workflows; Security concern noted",
                                 score=0.81,
                                 firmographics={"employee_count": 650, "industry": "AI Research & Products", "region": "US"},
                                 run_id=run_id)
        st.success(f"Sales step complete. Account: {out['account_id']}")
        with st.expander("Draft discovery email (LLM)", expanded=False):
            st.code(out["email_draft"], language="text")

with col3:
    if st.button("3) CS — onboarding & health"):
        db = json.loads(Path(STORE_FILE).read_text() if STORE_FILE.exists() else "{}")
        acct = "acct_lumina_enterprise" if "acct_lumina_enterprise" in db else list(db.keys())[0] if db else "acct_unknown"
        usage = {"active_seats": 28, "weekly_active": 22, "feature_usage": {"api_calls": 1240, "eval_runs": 42}}
        out = update_onboarding_and_health(store, account_id=acct, usage_summary=usage,
                                           risk="low", nba="Enable SSO and rollout team workspaces", run_id=run_id)
        st.success(f"CS step complete. Account: {out['account_id']}")
        with st.expander("Onboarding summary (LLM)", expanded=False):
            st.code(out["onboarding_summary"], language="text")

# Tools & Docs retrieval (context-aware query)
st.divider()
st.subheader("🧰 Tool Calls")
try:
    db = json.loads(Path(STORE_FILE).read_text())
    acc_id = list(db.keys())[0]
    packed = pack_context(db[acc_id])
    query_terms = []
    if any(e.get("type")=="page_view" and "/pricing" in e.get("path","") for e in packed["top_intent_events"]):
        query_terms += ["pricing","enterprise"]
    if "security" in (packed.get("last_sales_note","").lower()):
        query_terms += ["security","compliance","sso","saml"]
    if packed["stage"] in {"SQL","SAO"}:
        query_terms += ["sla","support"]
    default_query = " ".join(query_terms) or "pricing security sla"
except Exception:
    default_query = "pricing security sla"

q = st.text_input("Retrieve docs for AE (search query)", value=default_query)
if st.button("Search AE docs"):
    results = box_search(q)
    if results:
        for r in results:
            st.write(f"**{r['doc']['name']}** — score {r['score']}")
            st.caption(r['doc']['excerpt'])
        try:
            db = json.loads(Path(STORE_FILE).read_text())
            acc_id = list(db.keys())[0]
            issues = memory_guardrails(db[acc_id], results)
            if issues:
                st.warning("Guardrail warnings:")
                for i in issues:
                    st.write(f"- {i}")
        except Exception as e:
            st.caption(f"(Guardrails skipped: {e})")
    else:
        st.info("No docs found.")

# Coordinator summary
st.divider()
st.subheader("🧑‍✈️ Coordinator Summary")
if st.button("Compile exec summary"):
    try:
        db = json.loads(Path(STORE_FILE).read_text())
        acc_id = list(db.keys())[0]
        summary = make_exec_summary(db[acc_id])
        st.session_state['exec_summary'] = summary
        st.success("Summary created.")
    except Exception as e:
        st.error(f"Could not compile summary: {e}")
if 'exec_summary' in st.session_state:
    st.code(st.session_state['exec_summary'], language="text")

st.divider()
tab1, tab2, tab3, tab4 = st.tabs(["Timeline", "Account Memory", "Raw Store", "Evals"])

with tab1:
    st.subheader("Stitched Timeline (proves shared memory)")
    try:
        db = json.loads(Path(STORE_FILE).read_text())
    except Exception:
        db = {}
    if not db:
        st.info("No data yet. Run steps from the sidebar.")
    else:
        for acct_id, acct in db.items():
            st.markdown(f"### Account: `{acct_id}`")
            timeline = acct.get("timeline", [])
            if not timeline:
                st.write("_No timeline yet._")
            else:
                for item in timeline:
                    st.write(f"**[{item.get('ts')}] {item.get('source')} :: {item.get('action')}**")
                    st.json(item)

with tab2:
    st.subheader("Account Memory View")
    try:
        db = json.loads(Path(STORE_FILE).read_text())
    except Exception:
        db = {}
    if not db:
        st.info("No data yet.")
    else:
        for acct_id, acct in db.items():
            st.markdown(f"### Account: `{acct_id}`")
            cols = st.columns(3)
            with cols[0]:
                st.markdown("**Aliases**")
                st.json(acct.get("aliases", {}))
            with cols[1]:
                st.markdown("**Firmographics**")
                st.json(acct.get("firmographics", {}))
            with cols[2]:
                st.markdown("**Last Updated**")
                st.write(acct.get("last_updated"))
            st.markdown("**Marketing Touches**")
            st.json(acct.get("marketing", []))
            st.markdown("**Sales Notes**")
            st.json(acct.get("sales", []))
            st.markdown("**CS Health**")
            st.json(acct.get("cs", []))

with tab3:
    st.subheader("Raw JSON Store (for debugging, screenshots)")
    if STORE_FILE.exists():
        st.code(Path(STORE_FILE).read_text(), language="json")
    else:
        st.info("Store not created yet.")

with tab4:
    st.subheader("Guardrails & Evals")
    try:
        db = json.loads(Path(STORE_FILE).read_text())
    except Exception:
        db = {}
    if not db:
        st.info("No data yet.")
    else:
        for acct_id, acct in db.items():
            issues = basic_checks(acct)
            if issues:
                st.error("Issues detected:")
                for i in issues:
                    st.write(f"- {i}")
            else:
                st.success("All basic checks passed.")
