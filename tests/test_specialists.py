from __future__ import annotations

from src.nodes.specialists.contract_agent import ContractAgent
from src.nodes.specialists.email_agent import EmailAgent
from src.nodes.specialists.invoice_agent import InvoiceAgent
from src.nodes.specialists.report_agent import ReportAgent
from src.nodes.specialists.resume_agent import ResumeAgent


class TestContractAgent:
    def test_output_contains_required_sections(self, contract_state):
        agent = ContractAgent()
        result = agent.run(contract_state)

        output = result["specialist_output"]
        assert "## Contract Analysis" in output
        assert "**Parties:**" in output
        assert "**Term:**" in output
        assert "**Key Obligations:**" in output
        assert "**Risk Flags:**" in output
        assert "**Completeness Score:**" in output
        assert "[ContractAgent]" in result["trace"][0]

    def test_detects_missing_jurisdiction(self):
        state = {
            "entities": {
                "parties": ["A", "B"],
                "effective_date": "2024-01-01",
                "expiry_date": "2025-01-01",
                "value": None,
                "obligations": [],
                "jurisdiction": None,
            },
            "summary": "",
        }
        agent = ContractAgent()
        result = agent.run(state)
        assert "Missing jurisdiction" in result["specialist_output"]


class TestInvoiceAgent:
    def test_output_contains_required_sections(self, invoice_state):
        agent = InvoiceAgent()
        result = agent.run(invoice_state)

        output = result["specialist_output"]
        assert "## Invoice Analysis" in output
        assert "**Vendor → Client:**" in output
        assert "**Invoice #:**" in output
        assert "**Amount Due:**" in output
        assert "**Line Items:**" in output
        assert "**Validation:**" in output

    def test_line_items_rendered_as_table(self, invoice_state):
        agent = InvoiceAgent()
        result = agent.run(invoice_state)
        # Markdown table headers
        assert "| Description |" in result["specialist_output"]


class TestReportAgent:
    def test_output_contains_required_sections(self, report_state):
        agent = ReportAgent()
        result = agent.run(report_state)

        output = result["specialist_output"]
        assert "## Report Analysis" in output
        assert "**Title:**" in output
        assert "**Period:**" in output
        assert "**Key Metrics:**" in output
        assert "**Top Findings:**" in output
        assert "**Recommendations:**" in output
        assert "**Executive Briefing:**" in output


class TestEmailAgent:
    def test_output_contains_required_sections(self, email_state):
        agent = EmailAgent()
        result = agent.run(email_state)

        output = result["specialist_output"]
        assert "## Email Analysis" in output
        assert "**From → To:**" in output
        assert "**Intent:**" in output
        assert "**Priority:**" in output
        assert "**Action Items:**" in output
        assert "**Suggested Response:**" in output

    def test_priority_emoji_rendered(self, email_state):
        agent = EmailAgent()
        result = agent.run(email_state)
        # Medium priority → yellow circle
        assert "🟡" in result["specialist_output"]


class TestResumeAgent:
    def test_output_contains_required_sections(self, resume_state):
        agent = ResumeAgent()
        result = agent.run(resume_state)

        output = result["specialist_output"]
        assert "## Resume Analysis" in output
        assert "**Candidate:**" in output
        assert "**Experience:**" in output
        assert "**Top Skills:**" in output
        assert "**Fit Score:**" in output
        assert "**Strengths:**" in output
        assert "**Gaps:**" in output

    def test_fit_score_bounded(self, resume_state):
        agent = ResumeAgent()
        result = agent.run(resume_state)
        # Extract score from output
        import re
        match = re.search(r"\*\*Fit Score:\*\* (\d+)/10", result["specialist_output"])
        assert match is not None
        score = int(match.group(1))
        assert 0 <= score <= 10
