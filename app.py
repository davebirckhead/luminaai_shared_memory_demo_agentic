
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
from evals import basic_checks
from llm import USE_OPENAI

APP_TITLE = "LuminaAI — GTM Agent Demo (Lead → Account with Shared Memory, Agentic)"
DATA_PATH = Path("data")
STORE_FILE = DATA_PATH / "shared_memory.json"
SAMPLE_EVENTS_FILE = DATA_PATH / "sample_events.json"
LOGO_FILE = Path(__file__).parent / "assets" / "logo.png"

st.set_page_config(page_title="LuminaAI GTM Agents Demo", layout="wide", initial_sidebar_state="expanded")

# Anthropic-inspired styling
st.markdown("""
<style>
    /* Import system fonts similar to Anthropic */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* Global styles */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }

    /* Main background - light neutral */
    .stApp {
        background-color: #fafaf9;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e7e5e4;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {
        color: #131314;
        font-weight: 600;
    }

    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #131314;
        font-weight: 600;
        letter-spacing: -0.02em;
    }

    /* Logo styling */
    .logo-container {
        text-align: center;
        margin-bottom: 2rem;
    }

    .logo-container img {
        max-width: 100%;
        height: auto;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }

    /* Buttons */
    .stButton button {
        background-color: #d97757;
        color: white !important;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 500;
        transition: all 0.2s ease;
        box-shadow: 0 2px 4px rgba(217, 119, 87, 0.2);
    }

    .stButton button:hover {
        background-color: #c76647;
        color: white !important;
        box-shadow: 0 4px 8px rgba(217, 119, 87, 0.3);
        transform: translateY(-1px);
    }

    .stButton button:hover p {
        color: white !important;
    }

    /* Text inputs */
    .stTextInput input {
        border-radius: 8px;
        border: 1px solid #e7e5e4;
        padding: 0.5rem 0.75rem;
        transition: border-color 0.2s ease;
    }

    .stTextInput input:focus {
        border-color: #d97757;
        box-shadow: 0 0 0 3px rgba(217, 119, 87, 0.1);
    }

    /* Selectbox */
    .stSelectbox > div > div {
        border-radius: 8px;
        border-color: #e7e5e4;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: transparent;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #ffffff;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        color: #57534e;
        font-weight: 500;
        border: 1px solid #e7e5e4;
    }

    .stTabs [aria-selected="true"] {
        background-color: #d97757;
        color: white;
        border-color: #d97757;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background-color: #ffffff;
        border: 1px solid #e7e5e4;
        border-radius: 8px;
        color: #131314;
        font-weight: 500;
    }

    /* Divider */
    hr {
        border-color: #e7e5e4;
        margin: 2rem 0;
    }

    /* Code blocks */
    .stCodeBlock {
        border-radius: 8px;
        border: 1px solid #e7e5e4;
    }

    /* JSON viewer */
    .stJson {
        background-color: #ffffff;
        border: 1px solid #e7e5e4;
        border-radius: 8px;
    }

    /* Success/Error messages */
    .stSuccess {
        background-color: #dcfce7;
        color: #166534;
        border-radius: 8px;
    }

    .stError {
        background-color: #fee2e2;
        color: #991b1b;
        border-radius: 8px;
    }

    .stInfo {
        background-color: #dbeafe;
        color: #1e40af;
        border-radius: 8px;
    }

    /* Caption text */
    .caption {
        color: #78716c;
        font-size: 0.875rem;
    }
</style>
""", unsafe_allow_html=True)

def banner():
    # Use absolute path based on script location
    script_dir = Path(__file__).parent.absolute()
    logo_path = script_dir / "assets" / "lumina-logo.png"
    st.image(str(logo_path), width=400)

def load_sample_events() -> Dict[str, Any]:
    return json.loads(SAMPLE_EVENTS_FILE.read_text())

def load_store() -> MemoryStore:
    return MemoryStore(str(STORE_FILE))

def reset_store():
    STORE_FILE.write_text(json.dumps({}, indent=2))

def pretty_json(obj):
    st.json(json.loads(json.dumps(obj, indent=2, default=str)))

# --- UI ---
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
st.subheader("Planner")
user_goal = st.text_input("Goal", value="Convert lead to enterprise account, prep AE with docs, and set up a 2-week pilot.")
if st.button("Plan workflow"):
    plan = plan_workflow(user_goal)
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
                                 notes="Initiative: AI assistant for enterprise workflows; Champion: VP Ops",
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

# Tools & Docs retrieval (simulated Box)
st.divider()
st.subheader("Tool Calls")
q = st.text_input("Retrieve docs for AE (search query)", value="security enterprise pricing sla")
if st.button("Search AE docs"):
    results = box_search(q)
    if results:
        for r in results:
            st.write(f"**{r['doc']['name']}** — score {r['score']}")
            st.caption(r['doc']['excerpt'])
    else:
        st.info("No docs found.")

# Coordinator summary
st.divider()
st.subheader("Coordinator Summary")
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
