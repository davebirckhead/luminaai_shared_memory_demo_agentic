
import os, textwrap
from dotenv import load_dotenv
load_dotenv()

USE_OPENAI = bool(os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0.2"))

def _fallback(prompt: str, system: str = "", **kwargs) -> str:
    p = prompt.lower()
    if "multi-step plan" in p or "multi step plan" in p:
        return textwrap.dedent("""
        Plan:
        1) Marketing: Ingest lead touches and extract intent.
        2) Sales: Qualify account, draft discovery email.
        3) Tools: Retrieve pricing/security/SLA packet for AE.
        4) CS: Summarize onboarding status and risks.
        5) Coordinator: Exec summary + next-best-actions.
        """).strip()
    if "discovery email" in p:
        return textwrap.dedent("""
        Subject: Quick intro and next steps on LuminaAI assistants

        Hi team,
        Thanks for exploring LuminaAI. Based on your interest in enterprise workflows and API usage, let’s set up a 30-minute call to map your top use cases and success criteria.

        Agenda:
        • Goals & constraints
        • Security & pricing
        • 2‑week pilot scope

        Does Tue or Wed morning work?
        Best, Jane
        """).strip()
    if "executive summary" in p or "onboarding" in p:
        return "Onboarding in progress; adoption rising. Enable SSO; schedule pilot kickoff; share security pack; align KPIs."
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
