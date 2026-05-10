from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from src.graph.state import DocumentState


# ---------------------------------------------------------------------------
# Mock LLM factory
# ---------------------------------------------------------------------------

def make_mock_llm(json_response: str) -> MagicMock:
    """Create a mock LLM that returns a fixed JSON string."""
    mock_message = MagicMock()
    mock_message.content = json_response
    mock_llm = MagicMock()
    mock_llm.invoke.return_value = mock_message
    return mock_llm


@pytest.fixture
def mock_llm_contract():
    return make_mock_llm(
        '{"type": "contract", "confidence": 0.95, "reasoning": "Contains parties, terms, obligations"}'
    )


@pytest.fixture
def mock_llm_invoice():
    return make_mock_llm(
        '{"type": "invoice", "confidence": 0.92, "reasoning": "Contains line items and totals"}'
    )


@pytest.fixture
def mock_llm_report():
    return make_mock_llm(
        '{"type": "report", "confidence": 0.88, "reasoning": "Contains KPIs and findings"}'
    )


@pytest.fixture
def mock_llm_email():
    return make_mock_llm(
        '{"type": "email", "confidence": 0.97, "reasoning": "Has From/To/Subject headers"}'
    )


@pytest.fixture
def mock_llm_resume():
    return make_mock_llm(
        '{"type": "resume", "confidence": 0.93, "reasoning": "Contains work experience and skills"}'
    )


# ---------------------------------------------------------------------------
# Sample document states
# ---------------------------------------------------------------------------

@pytest.fixture
def contract_state() -> DocumentState:
    return DocumentState(
        raw_text="Service Agreement between TechCorp Ltd and DataSolutions Inc...",
        file_name="sample_contract.txt",
        doc_type="contract",
        confidence=0.95,
        entities={
            "parties": ["TechCorp Ltd", "DataSolutions Inc"],
            "effective_date": "2024-01-15",
            "expiry_date": "2025-01-14",
            "value": "USD $50,000",
            "obligations": ["Deliver monthly reports", "Maintain insurance"],
            "jurisdiction": "Delaware",
        },
        summary="A 12-month IT consulting agreement between TechCorp Ltd and DataSolutions Inc valued at $50,000.",
        specialist_output="",
        final_report="",
        processing_time=0.0,
        trace=["[Classifier] → contract (95%)"],
        error="",
    )


@pytest.fixture
def invoice_state() -> DocumentState:
    return DocumentState(
        raw_text="Invoice #INV-2024-0892 from CloudServices Pro to Acme Corporation...",
        file_name="sample_invoice.txt",
        doc_type="invoice",
        confidence=0.92,
        entities={
            "vendor": "CloudServices Pro",
            "client": "Acme Corporation",
            "invoice_number": "INV-2024-0892",
            "issue_date": "2024-11-01",
            "due_date": "2024-12-01",
            "items": [
                {"description": "Cloud Storage", "quantity": 1, "unit_price": 1200, "total": 1200},
                {"description": "API Access", "quantity": 1, "unit_price": 800, "total": 800},
                {"description": "Support Plan", "quantity": 1, "unit_price": 500, "total": 500},
            ],
            "total_amount": "2500.00",
            "currency": "USD",
        },
        summary="Invoice for cloud services rendered in October 2024 totaling USD $2,500.",
        specialist_output="",
        final_report="",
        processing_time=0.0,
        trace=["[Classifier] → invoice (92%)"],
        error="",
    )


@pytest.fixture
def report_state() -> DocumentState:
    return DocumentState(
        raw_text="Q3 2024 Sales Performance Report. Revenue $4.2M, up 18% YoY...",
        file_name="sample_report.txt",
        doc_type="report",
        confidence=0.88,
        entities={
            "title": "Q3 2024 Sales Performance Report",
            "author": "Jennifer Walsh",
            "date": "2024-10-15",
            "period": "Q3 2024",
            "key_metrics": {"Revenue": "$4.2M", "YoY Growth": "18%", "NPS": "67"},
            "findings": ["E-Commerce outperforms", "Premium membership strong", "Southeast underperforms"],
            "recommendations": ["Accelerate mobile app", "Expand membership", "Fix supply chain"],
        },
        summary="Q3 2024 delivered record revenue of $4.2M driven by e-commerce and Premium Membership.",
        specialist_output="",
        final_report="",
        processing_time=0.0,
        trace=["[Classifier] → report (88%)"],
        error="",
    )


@pytest.fixture
def email_state() -> DocumentState:
    return DocumentState(
        raw_text="From: Amanda Foster. Subject: Project Atlas — Timeline Update Request...",
        file_name="sample_email.txt",
        doc_type="email",
        confidence=0.97,
        entities={
            "sender": "Amanda Foster <a.foster@partnersolutions.com>",
            "recipient": "David Nguyen <d.nguyen@buildtech.io>",
            "subject": "Project Atlas — Timeline Update Request",
            "date": "2024-10-28",
            "intent": "request",
            "action_items": ["Provide updated Gantt chart by Nov 5", "Confirm migration go/no-go by Oct 31"],
            "priority": "medium",
        },
        summary="Email requesting project timeline update and migration decision for Project Atlas.",
        specialist_output="",
        final_report="",
        processing_time=0.0,
        trace=["[Classifier] → email (97%)"],
        error="",
    )


@pytest.fixture
def resume_state() -> DocumentState:
    return DocumentState(
        raw_text="Lucas Andrade, Senior Data Engineer, 6 years experience, Python/Spark/Kafka...",
        file_name="sample_resume.txt",
        doc_type="resume",
        confidence=0.93,
        entities={
            "name": "Lucas Andrade",
            "email": "lucas.andrade@email.com",
            "phone": "+1 (415) 555-0174",
            "location": "San Francisco, CA",
            "skills": ["Python", "Spark", "Kafka", "Airflow", "dbt", "SQL", "Snowflake"],
            "experience_years": 6,
            "education": "B.S. Computer Science — Boston University",
            "languages": ["English", "Portuguese", "Spanish"],
        },
        summary="Senior Data Engineer with 6 years of experience in large-scale data pipelines.",
        specialist_output="",
        final_report="",
        processing_time=0.0,
        trace=["[Classifier] → resume (93%)"],
        error="",
    )
