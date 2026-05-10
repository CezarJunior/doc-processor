from __future__ import annotations

import json
import re

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage

from src.graph.state import DocumentState


class ClassifierNode:
    """Classifies a document into one of the supported types using an LLM."""

    def __init__(self, llm: BaseChatModel) -> None:
        self.llm = llm

    def run(self, state: DocumentState) -> dict:
        raw_text: str = state.get("raw_text", "")
        snippet = raw_text[:1000]

        prompt = (
            "Classify this document into exactly one of: contract, invoice, report, email, resume.\n"
            "Return ONLY valid JSON with no markdown fences:\n"
            '{"type": "...", "confidence": 0.0, "reasoning": "..."}\n\n'
            f"Document:\n{snippet}"
        )

        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            content = response.content.strip()

            # Strip markdown fences if present
            fence_match = re.search(r"```(?:[a-z]*)?\n?([\s\S]*?)```", content)
            if fence_match:
                content = fence_match.group(1).strip()

            data = json.loads(content)
            doc_type = data.get("type", "report").lower().strip()
            confidence = max(0.0, min(1.0, float(data.get("confidence", 0.5))))
            reasoning = data.get("reasoning", "")
        except (json.JSONDecodeError, Exception):
            # Regex fallback
            content_raw = ""
            try:
                content_raw = response.content  # type: ignore[possibly-undefined]
            except Exception:
                content_raw = ""

            type_match = re.search(
                r'"type"\s*:\s*"([^"]+)"', content_raw, re.IGNORECASE
            )
            conf_match = re.search(
                r'"confidence"\s*:\s*([\d.]+)', content_raw, re.IGNORECASE
            )
            doc_type = type_match.group(1).lower().strip() if type_match else "report"
            confidence = max(0.0, min(1.0, float(conf_match.group(1)))) if conf_match else 0.5
            reasoning = "parsed via regex fallback"

        # Ensure valid type
        valid_types = ["contract", "invoice", "report", "email", "resume"]
        if doc_type not in valid_types:
            doc_type = "report"

        return {
            "doc_type": doc_type,
            "confidence": confidence,
            "trace": [
                f"[Classifier] → {doc_type} ({confidence:.0%}) | {reasoning[:80]}"
            ],
        }
