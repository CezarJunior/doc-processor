from __future__ import annotations

import os
import time

from langgraph.graph import END, StateGraph

from src.graph.state import DocumentState
from src.knowledge.summarizer_engine import LlamaIndexSummarizer
from src.nodes.classifier import ClassifierNode
from src.nodes.extractor import ExtractorNode
from src.nodes.specialists.contract_agent import ContractAgent
from src.nodes.specialists.email_agent import EmailAgent
from src.nodes.specialists.invoice_agent import InvoiceAgent
from src.nodes.specialists.report_agent import ReportAgent
from src.nodes.specialists.resume_agent import ResumeAgent
from src.nodes.summarizer import SummarizerNode
from src.utils.formatters import format_final_report


_compiled_graph = None


def _get_graph():
    """Return the compiled LangGraph, building it once and caching it."""
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph


def _make_llm():
    """Create the Groq LLM instance, or return None if key missing."""
    api_key = os.getenv("GROQ_API_KEY", "")
    if not api_key:
        return None
    try:
        from langchain_groq import ChatGroq
        from src.config import GROQ_MODEL

        return ChatGroq(model=GROQ_MODEL, api_key=api_key)
    except Exception:
        return None


def _route_specialist(state: DocumentState) -> str:
    doc_type = state.get("doc_type", "report")
    routing_map = {
        "contract": "contract_agent",
        "invoice": "invoice_agent",
        "report": "report_agent",
        "email": "email_agent",
        "resume": "resume_agent",
    }
    return routing_map.get(doc_type, "report_agent")


def build_graph():
    """Build and compile the LangGraph document processing pipeline."""
    llm = _make_llm()
    summarizer = LlamaIndexSummarizer()

    classifier = ClassifierNode(llm)  # type: ignore[arg-type]
    extractor = ExtractorNode(llm)    # type: ignore[arg-type]
    summarizer_node = SummarizerNode(summarizer)
    contract_agent = ContractAgent()
    invoice_agent = InvoiceAgent()
    report_agent = ReportAgent()
    email_agent = EmailAgent()
    resume_agent = ResumeAgent()

    def classify_node(state: DocumentState) -> dict:
        if llm is None:
            return {
                "doc_type": "report",
                "confidence": 0.0,
                "trace": ["[Classifier] ⚠️ GROQ_API_KEY not set — defaulting to 'report'"],
                "error": "GROQ_API_KEY environment variable is not set. Please add it to your .env file.",
            }
        try:
            return classifier.run(state)
        except Exception as exc:
            return {
                "doc_type": "report",
                "confidence": 0.0,
                "trace": [f"[Classifier] Error: {exc}"],
                "error": str(exc),
            }

    def extract_node(state: DocumentState) -> dict:
        if llm is None or state.get("error"):
            return {
                "entities": {},
                "trace": ["[Extractor] Skipped (no LLM available)"],
            }
        try:
            return extractor.run(state)
        except Exception as exc:
            return {
                "entities": {},
                "trace": [f"[Extractor] Error: {exc}"],
            }

    def summarize_node(state: DocumentState) -> dict:
        if state.get("error"):
            return {
                "summary": "Skipped due to pipeline error.",
                "trace": ["[Summarizer] Skipped — pipeline error"],
            }
        try:
            return summarizer_node.run(state)
        except Exception as exc:
            return {
                "summary": "Summary unavailable.",
                "trace": [f"[Summarizer] Error: {exc}"],
            }

    def route_node(state: DocumentState) -> dict:
        doc_type = state.get("doc_type", "report")
        return {"trace": [f"[Router] Routing to specialist: {doc_type}_agent"]}

    def run_contract(state: DocumentState) -> dict:
        return contract_agent.run(state)

    def run_invoice(state: DocumentState) -> dict:
        return invoice_agent.run(state)

    def run_report(state: DocumentState) -> dict:
        return report_agent.run(state)

    def run_email(state: DocumentState) -> dict:
        return email_agent.run(state)

    def run_resume(state: DocumentState) -> dict:
        return resume_agent.run(state)

    def finalize_node(state: DocumentState) -> dict:
        return {
            "final_report": "",
            "trace": ["[Finalizer] Report assembled"],
        }

    graph = StateGraph(DocumentState)

    graph.add_node("classifier", classify_node)
    graph.add_node("extractor", extract_node)
    graph.add_node("summarizer", summarize_node)
    graph.add_node("router", route_node)
    graph.add_node("contract_agent", run_contract)
    graph.add_node("invoice_agent", run_invoice)
    graph.add_node("report_agent", run_report)
    graph.add_node("email_agent", run_email)
    graph.add_node("resume_agent", run_resume)
    graph.add_node("finalize", finalize_node)

    graph.set_entry_point("classifier")
    graph.add_edge("classifier", "extractor")
    graph.add_edge("extractor", "summarizer")
    graph.add_edge("summarizer", "router")

    graph.add_conditional_edges(
        "router",
        _route_specialist,
        {
            "contract_agent": "contract_agent",
            "invoice_agent": "invoice_agent",
            "report_agent": "report_agent",
            "email_agent": "email_agent",
            "resume_agent": "resume_agent",
        },
    )

    for specialist in ["contract_agent", "invoice_agent", "report_agent", "email_agent", "resume_agent"]:
        graph.add_edge(specialist, "finalize")

    graph.add_edge("finalize", END)

    return graph.compile()


def process_document(text: str, file_name: str = "document.txt") -> DocumentState:
    """
    Run the full LangGraph pipeline on the given document text.

    Returns the final DocumentState including the assembled report.
    """
    app = _get_graph()
    start = time.time()

    initial_state: DocumentState = {
        "raw_text": text,
        "file_name": file_name,
        "doc_type": "",
        "confidence": 0.0,
        "entities": {},
        "summary": "",
        "specialist_output": "",
        "final_report": "",
        "processing_time": 0.0,
        "trace": [],
        "error": "",
    }

    result: DocumentState = app.invoke(initial_state)  # type: ignore[assignment]
    result["processing_time"] = round(time.time() - start, 2)

    # Re-assemble final report with correct processing_time
    result["final_report"] = format_final_report(result)

    return result
