from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SAMPLES_DIR = DATA_DIR / "samples"

GROQ_MODEL = "llama-3.3-70b-versatile"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"

DOCUMENT_TYPES = ["contract", "invoice", "report", "email", "resume"]

# Per-type extraction fields
EXTRACTION_SCHEMA: dict[str, list[str]] = {
    "contract": [
        "parties",
        "effective_date",
        "expiry_date",
        "value",
        "obligations",
        "jurisdiction",
    ],
    "invoice": [
        "vendor",
        "client",
        "invoice_number",
        "issue_date",
        "due_date",
        "items",
        "total_amount",
        "currency",
    ],
    "report": [
        "title",
        "author",
        "date",
        "period",
        "key_metrics",
        "findings",
        "recommendations",
    ],
    "email": [
        "sender",
        "recipient",
        "subject",
        "date",
        "intent",
        "action_items",
        "priority",
    ],
    "resume": [
        "name",
        "email",
        "phone",
        "location",
        "skills",
        "experience_years",
        "education",
        "languages",
    ],
}
