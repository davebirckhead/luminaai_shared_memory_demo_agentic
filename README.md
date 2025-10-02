
# LuminaAI GTM Agents Demo — Context-Aware Agentic Workflows

A runnable demo of **context-aware agentic GTM workflows** with shared memory across Marketing → Sales → CS for a fictional AI research + products company **LuminaAI**.

![LuminaAI Logo](assets/lumina-logo.png)

## What it shows

### Core Features
- **Lead → Account conversion** with shared memory stitched across agents
- **Context-aware planner** that adapts based on memory snapshots
- **Smart tool-calling** with context-aware query generation (simulated Box search)
- **Memory guardrails** that validate retrieved docs against customer intent signals
- **LLM integration** with OpenAI (or deterministic fallback)
- **Modern UI** with Anthropic-inspired design

### Agent Capabilities
- **Marketing Agent**: Ingests lead touches, extracts intent signals, maintains timeline
- **Sales Agent**: Enriches accounts, qualifies leads, generates discovery emails
- **CS Agent**: Monitors onboarding, tracks usage metrics, assesses risk
- **Planner Agent**: Decomposes goals into executable steps with memory awareness
- **Coordinator Agent**: Synthesizes cross-functional insights into executive summaries

### Context & Memory
- **Context Packing** (`context.py`): Extracts top intent events, stage, sales notes, usage patterns
- **Memory Guardrails** (`evals.py`): Validates that retrieved documents match customer signals
- **Shared Timeline**: Complete provenance tracking across all agent actions
- **Identity Resolution**: Multiple leads can map to the same account

## Quickstart

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment (optional, uses fallback mode without it)
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run the demo
streamlit run app.py
```

## Environment Variables

Create a `.env` file in the root directory:

```bash
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_TEMPERATURE=0.2
```

Without these variables, the app will use deterministic fallback responses.
