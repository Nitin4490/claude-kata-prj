# Design Note — GitHub Support Resolution System

## 1. Why 4 Separate Agents?

The kata requires "meaningful use of multiple agents." A single monolithic
agent that does everything in one prompt would technically work but would
conflate four distinct responsibilities:

| Agent | Single Responsibility | Why Separate? |
|---|---|---|
| Orchestrator | Understand case + plan | Separates intent parsing from execution |
| RAG Agent | Search docs + extract facts | Separates retrieval from reasoning |
| Tool Agent | Execute tools + summarise findings | Separates data gathering from judgment |
| Decision Agent | Weigh evidence + decide | Separates reasoning from action |

This separation means each agent can be replaced, tested, or improved
independently — e.g. swap the RAG agent's embedding model without touching
the decision logic.

---

## 2. RAG Design Choices

**Corpus:** 24 GitHub doc URLs covering plans, billing, REST API, PAT, and
SAML SSO — exactly as specified in the kata brief.

**Chunking:** 800-character chunks with 150-character overlap. This size
was chosen to fit meaningful passages while keeping retrieval granular
enough to avoid returning entire pages.

**Embedding model:** `all-MiniLM-L6-v2` via `sentence-transformers`.
Lightweight (~90MB), runs locally, no API cost. Adequate for this corpus size.

**Vector store:** ChromaDB with cosine similarity. Persistent local store
at `corpus/chroma_db/`. No external service needed — fully reproducible.

**Retrieval:** Top-4 passages per query. The RAG agent then uses a second
LLM call to extract structured facts rather than passing raw chunks directly
to the decision agent — this reduces noise.

---

## 3. Tool Layer Design

Two tiers intentionally:

**Direct tools** (`tool_functions.py`) — account-specific lookups that are
called on every case. Fast, deterministic, no network.

**MCP tools** (`github_mcp_server.py`) — cross-cutting capabilities exposed
via `fastmcp`:
- `check_platform_status` — always relevant (is GitHub itself down?)
- `get_case_history` — always relevant (has this failed before?)
- `escalate_case` — the formal escalation action

The MCP server can be run standalone and connected to any MCP-compatible
client, not just this agent pipeline.

---

## 4. Decision Logic

The Decision Agent follows explicit rules in its system prompt:

```
resolve  → clear root cause + actionable fix from docs/tools
clarify  → org not found, vague description, critical info missing
escalate → agent_attempts >= 3 OR enterprise SAML OR billing anomaly
           needing human + escalate_case MCP tool must be called
```

This avoids the common failure mode of LLMs making up resolutions when
evidence is insufficient.

---

## 5. Mock Data Design

The 14 business entities in `mock_db.py` are pre-populated with deliberate
problems that map to the 10 scenarios:

| Entity state | Triggers scenario |
|---|---|
| `ORG-102 billing_status = past_due` | Scenarios 2, 8 |
| `Entitlement source = billing_hold` | Scenarios 1, 2 |
| `TOK-402 sso_authorized = False` | Scenarios 3, 6 |
| `TOK-403 expiration_date` past | Scenario 3 |
| `API_USAGE request_count = 4980` | Scenario 4 |
| `SAML_CONFIGS certificate_expiry` near | Scenario 5 |
| `CASE-802 agent_attempts = 4` | Scenario 10 |
| `ORG-UNKNOWN` not in system | Scenario 9 |

Answers are NOT hardcoded — the agent discovers these through tool calls
at runtime.

---

## 6. Limitations

**Static mock data** — Real system would call GitHub's internal APIs.
The mock_db pattern makes it easy to swap in real API calls per tool.

**MCP transport** — The MCP server is wired via Python import in the
agent pipeline for simplicity. Full stdio transport (subprocess + JSON-RPC)
would be the production pattern but adds significant operational complexity
for a kata submission.

**RAG text quality** — Docs are HTML-stripped with regex, which loses
some structure (tables, code blocks). A proper HTML→Markdown converter
(e.g. `markdownify`) would improve chunk quality.

**No retries** — Claude API calls have no retry/backoff logic. In production,
transient failures would need handling.

**Embedding model** — `all-MiniLM-L6-v2` scores 0.52–0.73 on this corpus.
`text-embedding-3-small` or `bge-large` would give higher relevance scores.

---

## 7. What I Would Do Next

1. Replace mock_db with real GitHub REST API calls per tool
2. Add streaming output so support agents see progress in real time
3. Add a web UI (FastAPI + simple frontend) for the support team
4. Improve RAG with `markdownify` + structured extraction
5. Add evaluation metrics — measure decision accuracy across known cases
6. Wire MCP via full stdio transport with subprocess management
