from __future__ import annotations

import os


class LlamaIndexSummarizer:
    """
    Summarizes documents using LlamaIndex SummaryIndex (in-memory, no vector store).

    Falls back to a Groq-based direct summarization if LlamaIndex is unavailable
    or if the document is very short.
    """

    def __init__(self) -> None:
        self._llm = None
        self._embed_model = None
        # LlamaIndex path is disabled: Settings.llm=None activates MockLLM
        # which returns raw prompts instead of actual summaries. Always use
        # the Groq fallback (_groq_summarize) for correct output.
        self._ready = False

    def summarize(
        self,
        text: str,
        query: str = "Summarize the key points of this document in 3-5 sentences.",
    ) -> str:
        if not text.strip():
            return "No content to summarize."

        # Always use Groq-based summarization (LlamaIndex path disabled)
        return self._groq_summarize(text, query)

    def _groq_summarize(self, text: str, query: str) -> str:
        api_key = os.getenv("GROQ_API_KEY", "")
        if not api_key:
            # Pure extractive fallback — first 3 sentences
            sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
            return ". ".join(sentences[:3]) + ("." if sentences else "")

        try:
            from langchain_core.messages import HumanMessage
            from langchain_groq import ChatGroq

            from src.config import GROQ_MODEL

            llm = ChatGroq(model=GROQ_MODEL, api_key=api_key)
            prompt = f"{query}\n\nDocument:\n{text[:3000]}"
            response = llm.invoke([HumanMessage(content=prompt)])
            return response.content.strip()
        except Exception as exc:
            sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
            return ". ".join(sentences[:3]) + ("." if sentences else "")
