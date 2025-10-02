# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

LuminaAI GTM Agents Demo — A demonstration of agentic GTM (Go-To-Market) workflows with shared memory across Marketing → Sales → CS for a fictional AI research company. The system shows lead-to-account conversion with cross-agent memory stitching, LLM-powered drafting, and tool-calling capabilities.

## Running the Application

Start the Streamlit UI:
```bash
streamlit run app.py
```

Set `OPENAI_API_KEY` environment variable to enable live LLM generation. Without it, the system uses deterministic fallback responses defined in `llm.py`.

## Architecture

### Core Memory System (`memory.py`)
- **MemoryStore**: JSON-backed persistent store at `data/shared_memory.json`
- **AccountMemory**: Central data structure containing aliases, firmographics, marketing touches, sales notes, CS health records, and a unified timeline
- **Provenance**: Every action records source agent, action type, timestamp, and run_id for complete traceability
- Timeline stitching proves shared memory — each agent appends to the same account's timeline

### Identity Resolution (`identity.py`)
- Maps lead_ids to account_ids via `LEAD_TO_ACCOUNT` dictionary
- `resolve_account_id()`: Converts lead_id → account_id
- `add_aliases()`: Tracks lead_ids and emails as aliases on accounts

### Agents (`agents/`)
All agents follow the pattern: read account from store → add their domain data → append timeline entry → save

- **marketing.py**: `ingest_marketing_touch()` — Creates/updates accounts from lead events, extracts domain from email
- **sales.py**: `enrich_and_qualify()` — Adds firmographics, sales notes, qualification score; generates discovery email draft via LLM
- **cs.py**: `update_onboarding_and_health()` — Records usage metrics, risk level, next-best-action; generates onboarding summary via LLM
- **planner.py**: `plan_workflow()` — Decomposes user goals into multi-step execution plans with agent assignments
- **coordinator.py**: `make_exec_summary()` — Synthesizes cross-functional view from complete account memory

### LLM Integration (`llm.py`)
- Checks `OPENAI_API_KEY` to toggle between OpenAI (gpt-4o-mini default) and deterministic fallback
- `generate(system, prompt)`: Unified interface for all LLM calls
- Fallback contains canned responses for demos without API access

### Tool Calling (`tools/box_tool.py`)
- Simulated document search (Security, Pricing, SLA docs)
- `search(query)`: Tag-based matching with scoring

### Guardrails (`evals.py`)
- `basic_checks()`: Validates account has firmographics, marketing touches, proper sales stage

### UI (`app.py`)
Streamlit interface with:
1. Planner section to decompose goals
2. Three-step workflow buttons (Marketing → Sales → CS)
3. Tool/doc retrieval section
4. Coordinator summary generation
5. Four tabs: Timeline (proves memory stitching), Account Memory, Raw JSON Store, Evals

### Data
- `data/sample_events.json`: Three sample leads with marketing event sequences
- `data/shared_memory.json`: Runtime-generated shared memory store

## Key Concepts

**Shared Memory**: All agents read/write the same AccountMemory object, creating a unified timeline across Marketing → Sales → CS. This demonstrates cross-functional context preservation.

**Provenance Tracking**: Every modification records which agent, what action, when, and which run_id — critical for debugging and audit trails.

**Lead → Account Mapping**: Multiple leads can resolve to the same account (e.g., lead_101 and lead_102 both map to acct_lumina_enterprise), proving identity resolution and memory consolidation.

## Common Development Patterns

When adding a new agent:
1. Import MemoryStore, Provenance from memory
2. Create a dataclass for your domain's data structure in memory.py
3. Write a function that calls `store.get_or_create(account_id)`
4. Append your data to the appropriate list on AccountMemory
5. Call `acc.append_timeline(kind=..., data=..., prov=...)`
6. Call `store.upsert(acc)` to persist

When adding LLM generation:
- Use `llm.generate(system_prompt, user_prompt)`
- Add fallback logic in `llm._fallback()` for deterministic demo mode
