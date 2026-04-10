# GitHub Support Kata – Multi-Agent AI System

## 🚀 Overview

This project implements a **production-style multi-agent support system** designed to analyze GitHub support cases and generate structured, explainable resolutions.

The system combines:
- Retrieval-Augmented Generation (RAG)
- MCP-based tool integration
- Multi-agent orchestration
- Rule-based decision reasoning

---

## 🧠 Architecture

The system follows a **multi-agent pipeline**:

User Query
↓
RAG Agent (retrieve docs)
↓
Tool Agent (fetch business data via MCP)
↓
Decision Agent (analyze + decide)
↓
Response Agent (generate output)


---

## 🤖 Agents

| Agent | Responsibility |
|------|---------------|
| RAG Agent | Retrieves relevant GitHub documentation |
| Tool Agent | Calls tools via MCP (subscription, token, SAML) |
| Decision Agent | Determines issue type, findings, decision |
| Response Agent | Generates customer + internal responses |

---

## 🛠 Tools (via MCP)

- `check_subscription`
- `check_token`
- `check_saml`

All tools are registered and executed via a local MCP server.

---

## 📚 RAG (Documentation Retrieval)

- Uses a **normalized documentation corpus**
- Based on GitHub Docs (snapshot approach)
- Stored locally in `/docs`
- Retrieved using keyword-based matching (offline-friendly)

---

## 🧩 Business Entities

Implemented entities include:
- Subscription
- Token
- SAML Configuration

The system is designed to be extensible for additional entities.

---

## 📊 Output Format

Each support case produces:

```json
{
  "issue_type": "...",
  "evidence": {...},
  "tools_used": [...],
  "findings": [...],
  "decision": "resolve | clarify | escalate",
  "confidence": "...",
  "reason": "...",
  "customer_response": "...",
  "internal_note": "..."
}


How to run -

1. Activate environment
source venv/bin/activate

2. Run ingestion (optional)
python rag/ingest.py

3. Run scenarios
python -m scenarios.run_scenarios 1