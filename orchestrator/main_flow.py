from agents.rag_agent import RAGAgent
from agents.tool_agent import ToolAgent
from agents.decision_agent import DecisionAgent
from agents.response_agent import ResponseAgent

from utils.logger import logger

rag_agent = RAGAgent()
tool_agent = ToolAgent()
decision_agent = DecisionAgent()
response_agent = ResponseAgent()


def run_case(case_input: str):
    logger.info(f"Starting case processing: {case_input}")

    case = {
        "text": case_input,
        "org_id": "org_1"
    }

    # 🔹 Step 1 — RAG
    rag_output = rag_agent.run(case_input)
    logger.info("RAG completed")

    # 🔹 Step 2 — Tools
    tool_output = tool_agent.run(case)
    logger.info(f"Tools executed: {tool_output.get('tools_used')}")

    # 🔹 Step 3 — Decision
    decision_output = decision_agent.run(
        case,
        rag_output,
        tool_output
    )
    logger.info(f"Decision: {decision_output['decision']} | Reason: {decision_output['reason']}")

    # 🔹 Step 4 — Response
    response_output = response_agent.run(
        case,
        decision_output,
        rag_output,
        tool_output
    )

    logger.info("Response generated successfully")

    return {
        "issue_type": decision_output["issue_type"],
        "input": case_input,
        "evidence": rag_output,
        "evidence_used": decision_output.get("evidence_used", []),
        "tools_used": tool_output.get("tools_used", []),
        "findings": decision_output["findings"],
        "decision": decision_output["decision"],
        "confidence": decision_output["confidence"],  # ✅ ADDED
        "reason": decision_output["reason"],
        "customer_response": response_output["customer_response"],
        "internal_note": response_output["internal_note"]
    }