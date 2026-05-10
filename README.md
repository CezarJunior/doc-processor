---
title: Doc Processor
emoji: 📄
colorFrom: green
colorTo: teal
sdk: gradio
sdk_version: "5.29.0"
app_file: app.py
pinned: false
python_version: "3.10"
---

**English** · [Português](./README.pt.md)

# Autonomous Document Processor

A senior-level portfolio project demonstrating a **LangGraph stateful workflow** that classifies, extracts, summarizes, and analyzes documents using free AI services — Groq (LLM) and local HuggingFace embeddings.

## Architecture

```
                    ┌─────────────────────────────────────────┐
                    │         LangGraph State Machine          │
                    │                                          │
  Document ──────►  │  [Classifier]  (Groq LLM)               │
  (txt/pdf/docx)    │       │                                  │
                    │       ▼                                  │
                    │  [Extractor]   (Groq LLM)               │
                    │       │                                  │
                    │       ▼                                  │
                    │  [Summarizer]  (LlamaIndex SummaryIndex) │
                    │       │                                  │
                    │       ▼                                  │
                    │   [Router]  ──────────────────────────┐  │
                    │                                       │  │
                    │  ┌────────────────────────────────┐   │  │
                    │  │       Specialist Agents         │◄──┘  │
                    │  │  ContractAgent  InvoiceAgent    │      │
                    │  │  ReportAgent   EmailAgent       │      │
                    │  │  ResumeAgent                   │      │
                    │  └──────────────┬─────────────────┘      │
                    │                 ▼                         │
                    │           [Finalizer]                     │
                    └─────────────────────────────────────────┘
                                      │
                                      ▼
                             Structured Markdown Report
```

## Features

| Feature | Detail |
|---------|--------|
| Document Types | Contract, Invoice, Report, Email, Resume |
| LLM Provider | Groq (free tier) — `llama-3.3-70b-versatile` |
| Embeddings | Local HuggingFace — `BAAI/bge-small-en-v1.5` |
| Summarization | LlamaIndex `SummaryIndex` (in-memory, no FAISS) |
| Orchestration | LangGraph `StateGraph` with conditional routing |
| UI | Gradio 5 — 2 tabs: Process + History |
| Entity Extraction | Per-type schema with JSON parsing + regex fallback |
| Graceful Degradation | Clear error if GROQ_API_KEY missing |

## Quickstart

```bash
# 1. Clone the repo
git clone https://github.com/yourusername/doc-processor
cd doc-processor

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your free Groq API key (https://console.groq.com)
cp .env.example .env
# Edit .env and set GROQ_API_KEY=your_key_here

# 4. Run the app
python app.py
# Open http://localhost:7860
```

## Project Structure

```
doc-processor/
├── app.py                          # Gradio 5 UI (2 tabs)
├── requirements.txt
├── src/
│   ├── config.py                   # Constants, EXTRACTION_SCHEMA
│   ├── graph/
│   │   ├── state.py                # DocumentState TypedDict
│   │   └── doc_graph.py            # LangGraph StateGraph + process_document()
│   ├── nodes/
│   │   ├── classifier.py           # Groq-based classification
│   │   ├── extractor.py            # Groq-based entity extraction
│   │   ├── summarizer.py           # LlamaIndex summarization node
│   │   └── specialists/
│   │       ├── contract_agent.py   # Risk analysis, completeness score
│   │       ├── invoice_agent.py    # Validation, overdue detection
│   │       ├── report_agent.py     # KPIs, findings, recommendations
│   │       ├── email_agent.py      # Intent, priority, action items
│   │       └── resume_agent.py     # Fit score, strengths/gaps
│   ├── knowledge/
│   │   └── summarizer_engine.py    # LlamaIndex SummaryIndex wrapper
│   └── utils/
│       └── formatters.py           # Markdown report assembly
├── data/samples/                   # 5 realistic sample documents
├── tests/                          # 12 pytest tests (mocked LLM)
└── notebooks/
    └── 01_document_processing.ipynb
```

## How Each Node Works

### Classifier
Sends the first 1,000 characters to Groq with a strict JSON prompt. Parses the response for `type` and `confidence`. Falls back to regex extraction if JSON parsing fails. Defaults to `"report"` for unrecognized types.

### Extractor
Uses the `EXTRACTION_SCHEMA` dictionary to know which fields to extract per document type. Sends the full document + field list to Groq. Parses the JSON response with a regex fallback.

### Summarizer (LlamaIndex)
Creates an in-memory `SummaryIndex` from the document text, then queries it with `tree_summarize` response mode. No vector store or FAISS required. Falls back to Groq direct summarization if LlamaIndex fails.

### Specialist Agents
Each agent reads the `entities` dict from state and produces a structured markdown analysis. No additional LLM calls needed — purely deterministic formatting with business logic (overdue detection, risk flagging, fit scoring).

### Finalizer
Assembles the complete report using `format_final_report()` from `src/utils/formatters.py`.

## Sample Outputs

### Contract
```markdown
## Contract Analysis
**Parties:** TechCorp Ltd & DataSolutions Inc
**Term:** 2024-01-15 → 2025-01-14
**Value:** USD $50,000
**Key Obligations:**
- Deliver monthly reports
- Maintain insurance
**Risk Flags:**
- ✅ No major risks identified
**Completeness Score:** 10/10
```

### Invoice
```markdown
## Invoice Analysis
**Vendor → Client:** CloudServices Pro → Acme Corporation
**Invoice #:** INV-2024-0892
**Amount Due:** USD 2500.00
**Due Date:** 2024-12-01
| Description   | Qty | Unit Price | Total  |
|---------------|-----|-----------|--------|
| Cloud Storage | 1   | 1200       | 1200   |
| API Access    | 1   | 800        | 800    |
| Support Plan  | 1   | 500        | 500    |
```

### Email
```markdown
## Email Analysis
**From → To:** Amanda Foster → David Nguyen
**Intent:** 📋 Request
**Priority:** 🟡 Medium
**Action Items:**
- [ ] Provide updated Gantt chart by Nov 5
- [ ] Confirm migration go/no-go by Oct 31
```

## Docker

```bash
docker build -t doc-processor .
docker run -p 7860:7860 -e GROQ_API_KEY=your_key doc-processor
```

## Make Targets

```bash
make install   # pip install -r requirements.txt
make app       # python app.py
make test      # pytest tests/ -v
make clean     # remove __pycache__, .pyc files
```

## Tech Stack

- **LangGraph** — stateful multi-node workflow with conditional routing
- **LangChain + Groq** — free LLM inference (70B model)
- **LlamaIndex** — in-memory document summarization
- **HuggingFace Sentence Transformers** — local embeddings (no API cost)
- **Gradio 5** — modern reactive UI
- **Pydantic v2** — data validation
- **pytest** — 12 unit tests with mocked LLM

## License

MIT
