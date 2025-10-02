
# LuminaAI GTM Agents Demo — Lead → Account with Shared Memory (Agentic)

A runnable demo of **agentic GTM workflows with shared memory** across Marketing → Sales → CS for a fictional AI research + products company **LuminaAI**.

## What it shows
- Lead → Account conversion with **shared memory** stitched across agents
- **Planner agent** to decompose a user goal
- **Tool-calling** (simulated Box search for Security/Pricing/SLA docs)
- Agents that use an **LLM** (OpenAI if configured, otherwise a deterministic fallback)
- **Evals/guardrails** tab to sanity-check outputs
- Streamlit UI to run steps, inspect **Timeline / Account Memory / Evals / Raw Store**

## Quickstart
```bash
pip install -r requirements.txt
streamlit run app.py
```
Set `OPENAI_API_KEY` if you want live LLMs; otherwise the fallback generator will be used.
