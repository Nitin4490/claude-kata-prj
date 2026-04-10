# GitHub Technical Support Resolution System

A multi-agent AI-powered support resolution system for GitHub.com.
Built as the final kata for the Anthropic Academy course.

---

## What This System Does

A support agent submits a customer issue. The system automatically:

1. **Understands** the issue category (billing, auth, SAML, rate limit, etc.)
2. **Retrieves** relevant GitHub documentation via RAG
3. **Calls tools** to gather account-specific evidence
4. **Decides** whether to resolve, clarify, or escalate
5. **Generates** a customer-facing response and an internal support note

---

## Architecture — 4 Agents

```
Support Case Input
        │
        ▼
┌─────────────────────┐
│  Orchestrator Agent │  Understands the case, plans which tools to call
└─────────────────────┘
        │
   ┌────┴────┐
   ▼         ▼
┌──────────┐  ┌────────────┐
│ RAG Agent│  │ Tool Agent │
│ searches │  │ calls 7    │
│ 24 docs  │  │ tools incl │
│          │  │ 3 via MCP  │
└──────────┘  └────────────┘
   └────┬────┘
        ▼
┌─────────────────────┐
│  Decision Agent     │  Weighs docs + tool evidence → resolve/clarify/escalate
└─────────────────────┘
        │
        ▼
  Final Output JSON
  (customer response + internal note)
```

---

## Project Structure

```
github-support-kata/
├── corpus/
│   ├── ingest.py          # Fetch + embed 24 GitHub doc URLs into ChromaDB
│   ├── retrieval.py       # RAG search function used by agents
│   └── chroma_db/         # Persisted vector store (created after ingest)
├── data/
│   └── mock_db.py         # 14 business entities as mock data
├── src/
│   ├── agents/
│   │   └── support_agent.py   # All 4 agents + pipeline
│   ├── tools/
│   │   └── tool_functions.py  # 7 tool functions
│   └── mcp_server/
│       └── github_mcp_server.py  # MCP server (3 tools via fastmcp)
├── scenarios/
│   └── run_scenarios.py   # Runs all 10 scenarios
├── outputs/               # JSON outputs per scenario (created after run)
├── .env                   # ANTHROPIC_API_KEY
├── requirements.txt
├── README.md
└── DESIGN.md
```

---

## Setup Instructions

### 1. Clone and create virtual environment

```bash
git clone <repo-url>
cd github-support-kata
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set API key

Create a `.env` file in the project root:

```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### 4. Ingest the documentation corpus

Run once — fetches 24 GitHub doc URLs and stores embeddings in ChromaDB:

```bash
python corpus/ingest.py
```

Expected output:
```
Fetching 24 URLs...
  ✓ plans           12,453 chars
  ✓ billing          8,901 chars
  ...
✓ Ingestion complete. ~180 chunks in ChromaDB.
```

This takes 2–3 minutes on first run. The `all-MiniLM-L6-v2` embedding model
(~90MB) downloads automatically on first use.

---

## Running the Scenarios

### Run all 10 scenarios

```bash
python scenarios/run_scenarios.py 2>/dev/null
```

Outputs are saved to `outputs/scenario_NN_output.json` and a combined
`outputs/all_scenarios_summary.json`.

### Run a single quick test

```bash
python test_agent.py 2>/dev/null
```

---

## Scenarios Covered

| # | Scenario | Expected Decision |
|---|---|---|
| 1 | Feature entitlement dispute | resolve |
| 2 | Paid features locked (billing) | resolve |
| 3 | PAT failing for org resources | resolve |
| 4 | REST API rate limit complaint | resolve |
| 5 | SAML SSO login failure | resolve |
| 6 | Repeated unresolved auth issue | resolve |
| 7 | Ambiguous complaint | resolve |
| 8 | Billing + technical issue combined | resolve |
| 9 | Vague complaint — no org context | clarify |
| 10 | SAML failure — 4 prior attempts | escalate |

---

## Tool Layer

### Direct tools (4) — `src/tools/tool_functions.py`

| Tool | Purpose |
|---|---|
| `get_org_context` | Org + customer + subscription context |
| `check_plan_and_billing` | Subscription + invoice status |
| `check_entitlement` | Feature enabled/disabled + reason |
| `check_token_status` | PAT expired / revoked / SSO authorized |

### MCP tools (3) — `src/mcp_server/github_mcp_server.py`

| Tool | Purpose |
|---|---|
| `check_platform_status` | GitHub service health + active incidents |
| `get_case_history` | Prior attempts — escalation detection |
| `escalate_case` | Creates escalation artifact |

MCP server uses `fastmcp` with stdio transport.
To run the MCP server standalone:

```bash
python src/mcp_server/github_mcp_server.py
```

---

## Output Format

Each scenario produces:

```json
{
  "issue_type": "billing",
  "evidence": {
    "from_docs": "GitHub docs: billing hold suspends paid features...",
    "from_tools": "ORG-102 billing_status=past_due, INV-302 overdue"
  },
  "tools_used": ["get_org_context", "check_plan_and_billing", "check_entitlement"],
  "key_findings": "Org has overdue invoice. Actions blocked via billing_hold.",
  "decision": "resolve",
  "customer_response": "...",
  "internal_note": "..."
}
```

---

## Limitations and Next Improvements

See `DESIGN.md` for a full discussion.

**Quick summary:**
- Mock data is static — real system would connect to GitHub APIs
- MCP tools are called via Python import in agents; full stdio transport
  wiring would strengthen the MCP integration
- RAG corpus is HTML-stripped plain text; structured markdown extraction
  would improve retrieval precision
- No retry logic on Claude API calls
- Embedding model (`all-MiniLM-L6-v2`) is lightweight; a larger model
  would improve RAG relevance scores
