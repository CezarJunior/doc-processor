from __future__ import annotations

import importlib
import json
from unittest.mock import MagicMock, patch

import pytest

# Ensure the module is imported so patch() can resolve its attributes
import src.graph.doc_graph as doc_graph_module


class TestRouting:
    """Test that the routing logic sends each doc_type to the correct specialist."""

    def test_route_contract(self):
        state = {"doc_type": "contract"}
        assert doc_graph_module._route_specialist(state) == "contract_agent"

    def test_route_invoice(self):
        state = {"doc_type": "invoice"}
        assert doc_graph_module._route_specialist(state) == "invoice_agent"

    def test_route_email(self):
        state = {"doc_type": "email"}
        assert doc_graph_module._route_specialist(state) == "email_agent"

    def test_route_resume(self):
        state = {"doc_type": "resume"}
        assert doc_graph_module._route_specialist(state) == "resume_agent"

    def test_route_unknown_defaults_to_report(self):
        state = {"doc_type": "unknown_xyz"}
        assert doc_graph_module._route_specialist(state) == "report_agent"


class TestFullPipelineMock:
    """Test the full pipeline end-to-end with a mocked LLM and summarizer."""

    def test_pipeline_produces_final_report(self):
        classifier_response = '{"type": "email", "confidence": 0.97, "reasoning": "Email headers present"}'
        extractor_response = json.dumps({
            "sender": "Alice",
            "recipient": "Bob",
            "subject": "Hello",
            "date": "2024-01-01",
            "intent": "information",
            "action_items": ["Reply by Friday"],
            "priority": "low",
        })

        call_count = [0]

        def side_effect(messages):
            call_count[0] += 1
            mock_msg = MagicMock()
            mock_msg.content = classifier_response if call_count[0] == 1 else extractor_response
            return mock_msg

        mock_llm = MagicMock()
        mock_llm.invoke.side_effect = side_effect

        mock_summarizer_instance = MagicMock()
        mock_summarizer_instance.summarize.return_value = "This is an informational email from Alice to Bob."

        with patch.object(doc_graph_module, "_make_llm", return_value=mock_llm):
            with patch("src.graph.doc_graph.LlamaIndexSummarizer", return_value=mock_summarizer_instance):
                state = doc_graph_module.process_document(
                    "From: Alice\nTo: Bob\nSubject: Hello\n\nJust checking in.",
                    "test_email.txt",
                )

        assert state["doc_type"] == "email"
        assert "## Email Analysis" in state["specialist_output"]
        assert state["final_report"] != ""
        assert "# Document Processing Report" in state["final_report"]
        assert state["processing_time"] >= 0.0


class TestErrorHandling:
    """Test graceful degradation when the LLM is unavailable."""

    def test_no_api_key_returns_error_message(self):
        """When GROQ_API_KEY is missing, the pipeline should not crash."""
        mock_summarizer_instance = MagicMock()
        mock_summarizer_instance.summarize.return_value = "No summary."

        with patch.object(doc_graph_module, "_make_llm", return_value=None):
            with patch("src.graph.doc_graph.LlamaIndexSummarizer", return_value=mock_summarizer_instance):
                state = doc_graph_module.process_document("Some document text.", "test.txt")

        # Should not crash; should produce a final report even without an LLM
        assert state["final_report"] != ""
        # When no LLM, classifier sets an error and defaults doc_type to "report"
        assert state.get("doc_type") in ("report", ""), f"Unexpected doc_type: {state.get('doc_type')}"
