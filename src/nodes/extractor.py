from __future__ import annotations

import json
import re

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage

from src.config import EXTRACTION_SCHEMA
from src.graph.state import DocumentState


class ExtractorNode:
    """Extracts structured entities from the document based on its classified type."""

    def __init__(self, llm: BaseChatModel) -> None:
        self.llm = llm

    def run(self, state: DocumentState) -> dict:
        raw_text: str = state.get("raw_text", "")
        doc_type: str = state.get("doc_type", "report")
        fields = EXTRACTION_SCHEMA.get(doc_type, [])

        prompt = (
            f"Extract the following fields from this {doc_type} document.\n"
            "Return ONLY valid JSON with no markdown fences.\n"
            f"Fields: {json.dumps(fields)}\n"
            "Use null for missing fields. For list fields, return an array.\n\n"
            f"Document:\n{raw_text[:3000]}"
        )

        content: str = ""
        entities: dict = {}
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            content = response.content.strip()

            # Strip markdown fences
            fence_match = re.search(r"```(?:[a-z]*)?\n?([\s\S]*?)```", content)
            if fence_match:
                content = fence_match.group(1).strip()

            entities = json.loads(content)
        except (json.JSONDecodeError, Exception):
            # Regex fallback: try to grab JSON object from response
            try:
                match = re.search(r"\{.*\}", content, re.DOTALL)
                if match:
                    entities = json.loads(match.group())
            except Exception:
                entities = {field: None for field in fields}

        n = sum(1 for v in entities.values() if v is not None)
        return {
            "entities": entities,
            "trace": [f"[Extractor] Extracted {n}/{len(fields)} fields from {doc_type}"],
        }
