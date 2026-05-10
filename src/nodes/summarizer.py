from __future__ import annotations

from src.graph.state import DocumentState
from src.knowledge.summarizer_engine import LlamaIndexSummarizer


class SummarizerNode:
    """Generates a document summary using the LlamaIndex summarization engine."""

    def __init__(self, summarizer: LlamaIndexSummarizer) -> None:
        self.summarizer = summarizer

    def run(self, state: DocumentState) -> dict:
        raw_text: str = state.get("raw_text", "")
        summary = self.summarizer.summarize(raw_text)
        word_count = len(summary.split())
        return {
            "summary": summary,
            "trace": [
                f"[Summarizer] Generated {word_count}-word summary via LlamaIndex"
            ],
        }
