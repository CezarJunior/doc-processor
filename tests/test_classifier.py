from __future__ import annotations

import pytest

from src.nodes.classifier import ClassifierNode


class TestClassifier:
    """Tests for ClassifierNode."""

    def test_classifies_contract(self, mock_llm_contract):
        node = ClassifierNode(mock_llm_contract)
        state = {"raw_text": "This Service Agreement is entered into between TechCorp Ltd and DataSolutions Inc."}
        result = node.run(state)
        assert result["doc_type"] == "contract"
        assert result["confidence"] == pytest.approx(0.95)
        assert any("contract" in t for t in result["trace"])

    def test_classifies_invoice(self, mock_llm_invoice):
        node = ClassifierNode(mock_llm_invoice)
        state = {"raw_text": "INVOICE #INV-2024-0892. Bill To: Acme Corporation. Total: $2,500.00"}
        result = node.run(state)
        assert result["doc_type"] == "invoice"
        assert result["confidence"] == pytest.approx(0.92)
        assert any("invoice" in t for t in result["trace"])

    def test_classifies_resume(self, mock_llm_resume):
        node = ClassifierNode(mock_llm_resume)
        state = {"raw_text": "Lucas Andrade | Senior Data Engineer | Python, Spark, Kafka | 6 years experience"}
        result = node.run(state)
        assert result["doc_type"] == "resume"
        assert result["confidence"] == pytest.approx(0.93)
        assert len(result["trace"]) == 1

    def test_fallback_on_invalid_type(self):
        """When LLM returns an unrecognized type, fallback to 'report'."""
        from unittest.mock import MagicMock
        mock_msg = MagicMock()
        mock_msg.content = '{"type": "unknown_type", "confidence": 0.5, "reasoning": "?"}'
        mock_llm = MagicMock()
        mock_llm.invoke.return_value = mock_msg

        node = ClassifierNode(mock_llm)
        result = node.run({"raw_text": "Some document"})
        assert result["doc_type"] == "report"
