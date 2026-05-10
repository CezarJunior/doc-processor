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
        self._ready = False
        self._init_llamaindex()

    def _init_llamaindex(self) -> None:
        try:
            from llama_index.core import Settings
            from llama_index.embeddings.huggingface import HuggingFaceEmbedding

            from src.config import EMBED_MODEL

            embed = HuggingFaceEmbedding(model_name=EMBED_MODEL)
            Settings.embed_model = embed
            # Use no LLM for pure summarization — rely on tree summarize
            Settings.llm = None
            self._embed_model = embed
            self._ready = True
        except Exception:
            self._ready = False

    def summarize(
        self,
        text: str,
        query: str = "Summarize the key points of this document in 3-5 sentences.",
    ) -> str:
        if not text.strip():
            return "No content to summarize."

        if self._ready:
            try:
                return self._llamaindex_summarize(text, query)
            except Exception:
                pass

        # Fallback: Groq direct summarization
        return self._groq_summarize(text, query)

    def _llamaindex_summarize(self, text: str, query: str) -> str:
        from llama_index.core import Document, SummaryIndex

        doc = Document(text=text)
        index = SummaryIndex.from_documents([doc])
        query_engine = index.as_query_engine(response_mode="tree_summarize")
        response = query_engine.query(query)
        return str(response).strip()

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
