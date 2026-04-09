"""
GitHub Support Resolution System — True Multi-Agent Design.

4 distinct agents, each with a single responsibility:

  OrchestratorAgent  → understands case, plans which agents to call
  RAGAgent           → searches GitHub docs corpus
  ToolAgent          → calls account/billing/token tools
  DecisionAgent      → weighs evidence, produces final outcome
"""

import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import anthropic
from dotenv import load_dotenv

from corpus.retrieval import retrieve_formatted
from src.tools.tool_functions import (
    get_org_context, check_plan_and_billing, check_entitlement,
    check_token_status, get_prior_case_history, check_service_status, create_escalation,
)
from src.mcp_server.github_mcp_server import (
    check_platform_status, get_case_history, escalate_case,
)

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
MODEL  = "claude-sonnet-4-20250514"

TOOL_FN_MAP = {
    "get_org_context":        get_org_context,
    "check_plan_and_billing": check_plan_and_billing,
    "check_entitlement":      check_entitlement,
    "check_token_status":     check_token_status,
    "get_prior_case_history": get_prior_case_history,
    "check_platform_status":  check_platform_status,
    "get_case_history":       get_case_history,
    "escalate_case":          escalate_case,
}

def _call_tool(name, inputs):
    fn = TOOL_FN_MAP.get(name)
    if not fn:
        return {"error": f"Unknown tool: {name}"}
    try:
        return fn(**inputs)
    except Exception as e:
        return {"error": str(e)}

def _llm(system, user, max_tokens=1024):
    return client.messages.create(
        model=MODEL, max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}]
    )

# ── Agent 1: Orchestrator ────────────────────────────────────────────────────
def orchestrator_agent(case: dict) -> dict:
    system = """You are a GitHub support orchestrator.
Given a support case, produce a JSON investigation plan:
{
  "issue_category": "billing|entitlement|authentication|rate_limit|saml|platform|ambiguous",
  "rag_query": "natural language query for documentation search",
  "tools_to_call": [
    {"tool": "tool_name", "params": {"param": "value"}}
  ],
  "reasoning": "1-2 sentences on why you chose these tools"
}
Tool options: get_org_context, check_plan_and_billing, check_entitlement,
check_token_status, get_prior_case_history, check_platform_status,
get_case_history, escalate_case.
Always include get_org_context first (unless org_id clearly unknown/missing).
Always include get_case_history to check for repeated failures.
Output ONLY the JSON object."""

    user = f"""Case ID   : {case.get('case_id')}
Org ID    : {case.get('org_id')}
Title     : {case.get('title')}
Description: {case.get('description')}
Token ID  : {case.get('token_id', 'not provided')}
Feature   : {case.get('feature_name', 'not specified')}"""

    resp = _llm(system, user, max_tokens=800)
    text = resp.content[0].text.strip()
    try:
        s, e = text.find("{"), text.rfind("}") + 1
        plan = json.loads(text[s:e])
    except Exception:
        plan = {
            "issue_category": "ambiguous",
            "rag_query": case.get("description", ""),
            "tools_to_call": [
                {"tool": "get_org_context",  "params": {"org_id": case.get("org_id", "")}},
                {"tool": "get_case_history", "params": {"case_id": case.get("case_id", "")}},
            ],
            "reasoning": "Fallback plan."
        }
    print(f"  [Orchestrator] category={plan.get('issue_category')} | "
          f"tools={[t['tool'] for t in plan.get('tools_to_call', [])]}")
    return plan

# ── Agent 2: RAG Agent ───────────────────────────────────────────────────────
def rag_agent(query: str) -> dict:
    raw = retrieve_formatted(query, n_results=4)
    system = """You are a GitHub documentation specialist.
Given retrieved documentation passages, extract key facts.
Return JSON:
{
  "relevant_facts": ["fact 1 [source:plans]", "fact 2 [source:rate_limits]"],
  "doc_sources": [
    {"source": "source_name", "url": "full_url_from_passage"}
  ],
  "documentation_summary": "2-3 sentence summary citing sources"
}
Always include the source name in [source:name] after each fact.
Extract the URL from each passage header and include in doc_sources.
Output ONLY the JSON."""
    resp = _llm(system, f"Query: {query}\n\nPassages:\n{raw}", max_tokens=700)
    text = resp.content[0].text.strip()
    try:
        s, e = text.find("{"), text.rfind("}") + 1
        result = json.loads(text[s:e])
    except Exception:
        result = {"relevant_facts": [], "doc_sources": [], "documentation_summary": raw[:200]}
    print(f"  [RAG Agent] '{query[:55]}...' → {len(result.get('relevant_facts', []))} facts")
    return result

# ── Agent 3: Tool Agent ──────────────────────────────────────────────────────
def tool_agent(tools_to_call: list, case: dict) -> dict:
    tool_results = {}
    tools_used   = []

    for tp in tools_to_call:
        name   = tp.get("tool")
        params = dict(tp.get("params", {}))
        if name == "check_token_status" and "token_id" not in params:
            if case.get("token_id"):
                params["token_id"] = case["token_id"]
            else:
                continue
        if name == "check_entitlement" and "feature_name" not in params:
            if case.get("feature_name"):
                params["feature_name"] = case["feature_name"]
            else:
                continue
        result = _call_tool(name, params)
        tool_results[name] = result
        tools_used.append(name)
        print(f"  [Tool Agent]  {name} → {str(result.get('reasoning_hint',''))[:80]}")

    system = """Analyze these tool results from a GitHub support investigation.
Return JSON:
{
  "account_status": "summary of org/billing/plan state",
  "problem_identified": "specific problem found, or null",
  "escalation_signals": ["signals suggesting escalation"],
  "missing_information": ["info still needed"],
  "tools_summary": "2-3 sentence summary"
}
Output ONLY the JSON."""
    resp = _llm(system, json.dumps(tool_results, default=str, indent=2), max_tokens=600)
    text = resp.content[0].text.strip()
    try:
        s, e = text.find("{"), text.rfind("}") + 1
        findings = json.loads(text[s:e])
    except Exception:
        findings = {"tools_summary": str(tool_results)[:300],
                    "problem_identified": None,
                    "escalation_signals": [], "missing_information": []}
    findings["raw_results"] = tool_results
    findings["tools_used"]  = tools_used
    return findings

# ── Agent 4: Decision Agent ──────────────────────────────────────────────────
def decision_agent(case: dict, plan: dict, rag: dict, tools: dict) -> dict:
    system = """You are a senior GitHub support decision agent.
Given investigation plan, documentation facts, and tool findings, decide:

- "resolve"  : clear root cause + actionable fix available
- "clarify"  : org not found, vague description, or critical info missing
- "escalate" : escalation_signals present OR agent_attempts >= 3 OR
               enterprise SAML beyond standard steps

Return JSON:
{
  "issue_type": "billing|entitlement|authentication|rate_limit|saml|platform|ambiguous",
  "evidence": {
    "from_docs": "key documentation facts used",
    "from_tools": "key tool findings used"
  },
  "tools_used": ["list"],
  "key_findings": "2-3 sentence summary",
  "decision": "resolve|clarify|escalate",
  "customer_response": "professional response to send to customer",
  "internal_note": "technical note for support team"
}
Output ONLY the JSON."""

    user = f"""Case: {case.get('case_id')} — {case.get('title')}

Plan:
{json.dumps(plan, indent=2)}

Documentation:
{json.dumps(rag, indent=2)}

Tool Findings:
{json.dumps(tools, indent=2, default=str)}"""

    resp = _llm(system, user, max_tokens=1500)
    text = resp.content[0].text.strip()
    try:
        s, e = text.find("{"), text.rfind("}") + 1
        result = json.loads(text[s:e])
    except Exception:
        result = {
            "issue_type": plan.get("issue_category", "unknown"),
            "evidence": {"from_docs": "", "from_tools": ""},
            "tools_used": tools.get("tools_used", []),
            "key_findings": text[:300],
            "decision": "clarify",
            "customer_response": "We need more information to assist you.",
            "internal_note": f"Parse error. Raw: {text[:200]}"
        }
    print(f"  [Decision Agent] → {result.get('decision','?').upper()} | {result.get('issue_type','?')}")
    return result

# ── Main pipeline ────────────────────────────────────────────────────────────
def run_support_agent(case: dict) -> dict:
    """Orchestrator → RAG Agent + Tool Agent → Decision Agent"""
    print(f"\n{'='*60}")
    print(f"  {case.get('case_id')} — {case.get('title')}")
    print(f"{'='*60}")

    plan          = orchestrator_agent(case)
    rag_result    = rag_agent(plan.get("rag_query", case.get("description", "")))
    tool_findings = tool_agent(plan.get("tools_to_call", []), case)
    outcome       = decision_agent(case, plan, rag_result, tool_findings)

    if outcome.get("decision") == "escalate":
        esc = escalate_case(
            case_id=case.get("case_id", ""),
            reason=outcome.get("key_findings", "Escalation required"),
            findings_summary=outcome.get("evidence", {}).get("from_tools", "")
        )
        outcome["escalation_artifact"] = esc
        print(f"  [MCP] Escalation → {esc.get('escalation_id')}")

    return outcome
