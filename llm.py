
import os, textwrap
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

USE_OPENAI = bool(os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0.2"))

def _fallback(prompt: str, system: str = "", **kwargs) -> str:
    p = prompt.lower()
    if "create a multi-step plan" in p or "create a multi step plan" in p:
        return textwrap.dedent("""
        Plan:
        1) Marketing: Ingest recent lead touches and extract key intent signals.
        2) Sales: Qualify the account, draft a discovery email, propose next steps.
        3) Tools: Retrieve relevant docs (SLA, Pricing, Security) for the AE.
        4) CS: If usage exists, summarize onboarding status and risks.
        5) Coordinator: Compile an exec summary and next-best-actions.
        """).strip()
    if "draft a discovery email" in p:
        return textwrap.dedent("""
        Subject: Quick intro and next steps on LuminaAI assistants

        Hi Alex,
        Thanks for exploring LuminaAI. Based on your interest in enterprise workflows and API usage, I propose a 30‑minute call to map your top use cases and success criteria.

        Agenda:
        • Confirm team goals and constraints
        • Review security and pricing
        • Define a 2‑week pilot scope

        Does Tuesday or Wednesday morning work?
        Best, Jane
        """).strip()
    if "summarize onboarding status" in p:
        return "Onboarding in progress; adoption rising with 22 WAU/28 seats. No critical risks; enable SSO and roll out templates."
    if "generate next best actions" in p or "next best actions" in p:
        return "Enable SSO; schedule pilot kickoff; share security pack; configure two workflows; align on KPIs."
    if "classify goal" in p:
        return "goal_class=lead_to_account_with_sales_and_cs"
    return "Summary: strong pricing/docs intent; recommend AE follow-up and pilot scoping."

def generate(system: str, prompt: str, **kwargs) -> str:
    if not USE_OPENAI:
        return _fallback(prompt, system=system, **kwargs)
    try:
        from openai import OpenAI
        client = OpenAI()
        rsp = client.chat.completions.create(
            model=MODEL,
            temperature=TEMPERATURE,
            messages=[{"role":"system","content":system},{"role":"user","content":prompt}],
        )
        return rsp.choices[0].message.content
    except Exception as e:
        return _fallback(f"{prompt}\n\n[openai_error: {e}]")
