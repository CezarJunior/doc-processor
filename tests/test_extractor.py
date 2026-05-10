from __future__ import annotations

import json
from unittest.mock import MagicMock

from src.nodes.extractor import ExtractorNode


def make_llm_returning(payload: dict) -> MagicMock:
    mock_msg = MagicMock()
    mock_msg.content = json.dumps(payload)
    mock_llm = MagicMock()
    mock_llm.invoke.return_value = mock_msg
    return mock_llm


class TestExtractor:
    """Tests for ExtractorNode."""

    def test_extracts_contract_fields(self):
        payload = {
            "parties": ["TechCorp Ltd", "DataSolutions Inc"],
            "effective_date": "2024-01-15",
            "expiry_date": "2025-01-14",
            "value": "USD $50,000",
            "obligations": ["Deliver reports", "Maintain insurance"],
            "jurisdiction": "Delaware",
        }
        node = ExtractorNode(make_llm_returning(payload))
        state = {"raw_text": "Contract text...", "doc_type": "contract"}
        result = node.run(state)

        assert result["entities"]["jurisdiction"] == "Delaware"
        assert "TechCorp Ltd" in result["entities"]["parties"]
        assert "[Extractor]" in result["trace"][0]

    def test_extracts_invoice_fields(self):
        payload = {
            "vendor": "CloudServices Pro",
            "client": "Acme Corporation",
            "invoice_number": "INV-2024-0892",
            "issue_date": "2024-11-01",
            "due_date": "2024-12-01",
            "items": [{"description": "Cloud Storage", "quantity": 1, "unit_price": 1200, "total": 1200}],
            "total_amount": "2500.00",
            "currency": "USD",
        }
        node = ExtractorNode(make_llm_returning(payload))
        state = {"raw_text": "Invoice text...", "doc_type": "invoice"}
        result = node.run(state)

        assert result["entities"]["invoice_number"] == "INV-2024-0892"
        assert result["entities"]["total_amount"] == "2500.00"
        assert result["entities"]["currency"] == "USD"

    def test_extracts_email_fields(self):
        payload = {
            "sender": "Amanda Foster <a.foster@ps.com>",
            "recipient": "David Nguyen <d.nguyen@bt.io>",
            "subject": "Project Atlas",
            "date": "2024-10-28",
            "intent": "request",
            "action_items": ["Update Gantt", "Confirm migration"],
            "priority": "medium",
        }
        node = ExtractorNode(make_llm_returning(payload))
        state = {"raw_text": "Email text...", "doc_type": "email"}
        result = node.run(state)

        assert result["entities"]["intent"] == "request"
        assert result["entities"]["priority"] == "medium"
        assert len(result["entities"]["action_items"]) == 2
