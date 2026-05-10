from __future__ import annotations

import os
import traceback
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

import gradio as gr

from src.config import SAMPLES_DIR
from src.graph.doc_graph import process_document

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_SAMPLE_FILES: dict[str, Path] = {
    "Contract": SAMPLES_DIR / "sample_contract.txt",
    "Invoice": SAMPLES_DIR / "sample_invoice.txt",
    "Report": SAMPLES_DIR / "sample_report.txt",
    "Email": SAMPLES_DIR / "sample_email.txt",
    "Resume": SAMPLES_DIR / "sample_resume.txt",
}


def _read_file(path: str | Path) -> str:
    """Read a text, PDF, or DOCX file and return its text content."""
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        try:
            from pypdf import PdfReader

            reader = PdfReader(str(path))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            return f"[PDF read error: {exc}]"

    if suffix == ".docx":
        try:
            from docx import Document

            doc = Document(str(path))
            return "\n".join(p.text for p in doc.paragraphs)
        except Exception as exc:
            return f"[DOCX read error: {exc}]"

    # Plain text / markdown
    return path.read_text(encoding="utf-8", errors="replace")


def load_sample(sample_name: str) -> str:
    """Load a sample document text for the given sample name."""
    file_path = _SAMPLE_FILES.get(sample_name)
    if file_path is None or not file_path.exists():
        return f"[Sample file not found: {sample_name}]"
    return _read_file(file_path)


# ---------------------------------------------------------------------------
# Core processing handler
# ---------------------------------------------------------------------------

def process_handler(
    file_obj,        # Gradio 5: filepath string or None
    text_input: str,
    history: list,
) -> tuple[str, str, str, float, list]:
    """
    Process a document from either a file upload or the text area.

    Returns: (trace_text, final_report_md, doc_type, confidence_pct, updated_history)
    """
    api_key = os.getenv("GROQ_API_KEY", "")
    if not api_key:
        msg = (
            "## ⚠️ GROQ_API_KEY is not set\n\n"
            "Please create a `.env` file in the project root:\n"
            "```\nGROQ_API_KEY=your_key_here\n```\n"
            "Get a free API key at https://console.groq.com"
        )
        return "No API key configured.", msg, "—", 0.0, history or []

    # Resolve source text
    text = ""
    file_name = "document.txt"

    if file_obj is not None:
        fp = Path(str(file_obj))
        file_name = fp.name
        text = _read_file(fp)
    elif text_input and text_input.strip():
        text = text_input.strip()
        file_name = "pasted_document.txt"

    if not text.strip():
        return (
            "No document provided.",
            "Please upload a file or paste text into the text area, then click **Process Document**.",
            "—",
            0.0,
            history or [],
        )

    try:
        state = process_document(text, file_name)
    except Exception as exc:
        tb = traceback.format_exc()
        err_report = f"# Processing Error\n\n```\n{tb}\n```"
        return f"Error: {exc}", err_report, "unknown", 0.0, history or []

    trace = state.get("trace", [])
    trace_text = "\n".join(f"  {step}" for step in trace)

    doc_type = state.get("doc_type", "unknown")
    confidence = round(state.get("confidence", 0.0) * 100, 1)
    final_report = state.get("final_report", "_No report generated._")
    proc_time = state.get("processing_time", 0.0)

    # Update history
    history = list(history or [])
    history.append({
        "file": file_name,
        "type": doc_type,
        "confidence": f"{confidence}%",
        "time_s": f"{proc_time:.1f}s",
    })

    return trace_text, final_report, doc_type, confidence, history


def history_to_rows(history: list) -> list[list]:
    if not history:
        return []
    return [
        [h.get("file", ""), h.get("type", ""), h.get("confidence", ""), h.get("time_s", "")]
        for h in history
    ]


# ---------------------------------------------------------------------------
# Gradio UI
# ---------------------------------------------------------------------------

WELCOME_MD = """
# Autonomous Document Processor

Upload a document (TXT, PDF, DOCX, MD) **or** paste text below, then click **Process Document**.

**Pipeline:** Classify → Extract Entities → Summarize (LlamaIndex) → Specialist Agent → Report

**Supported types:** Contract · Invoice · Report · Email · Resume
"""

with gr.Blocks(title="Doc Processor", theme=gr.themes.Soft()) as demo:
    history_state = gr.State([])

    with gr.Tabs():

        # ── Tab 1: Process ──────────────────────────────────────────────────
        with gr.Tab("Process Document"):
            gr.Markdown(WELCOME_MD)

            file_input = gr.File(
                label="Upload Document (TXT, PDF, DOCX, MD)",
                file_types=[".txt", ".pdf", ".docx", ".md"],
                type="filepath",
            )

            gr.Markdown("**Or paste your document text directly:**")
            text_area = gr.Textbox(
                label="Document Text",
                lines=7,
                placeholder="Paste your document content here…",
            )

            gr.Markdown("**Or load a built-in sample:**")
            with gr.Row():
                btn_contract = gr.Button("Contract", size="sm")
                btn_invoice  = gr.Button("Invoice",  size="sm")
                btn_report   = gr.Button("Report",   size="sm")
                btn_email    = gr.Button("Email",    size="sm")
                btn_resume   = gr.Button("Resume",   size="sm")

            # Wire sample buttons → text_area
            btn_contract.click(fn=lambda: load_sample("Contract"), outputs=[text_area])
            btn_invoice.click( fn=lambda: load_sample("Invoice"),  outputs=[text_area])
            btn_report.click(  fn=lambda: load_sample("Report"),   outputs=[text_area])
            btn_email.click(   fn=lambda: load_sample("Email"),    outputs=[text_area])
            btn_resume.click(  fn=lambda: load_sample("Resume"),   outputs=[text_area])

            process_btn = gr.Button("Process Document", variant="primary", size="lg")

            with gr.Row():
                doc_type_out    = gr.Textbox(label="Document Type", interactive=False, scale=1)
                confidence_out  = gr.Number(label="Confidence %",   interactive=False, scale=1)

            trace_out = gr.Textbox(
                label="Processing Steps",
                lines=8,
                interactive=False,
            )

            report_out = gr.Markdown(label="Final Report")

            process_btn.click(
                fn=process_handler,
                inputs=[file_input, text_area, history_state],
                outputs=[trace_out, report_out, doc_type_out, confidence_out, history_state],
            )

        # ── Tab 2: History ──────────────────────────────────────────────────
        with gr.Tab("History"):
            gr.Markdown("## Processed Documents")

            history_table = gr.Dataframe(
                headers=["Filename", "Type", "Confidence", "Time"],
                datatype=["str", "str", "str", "str"],
                interactive=False,
                wrap=True,
            )

            refresh_btn = gr.Button("Refresh History")
            refresh_btn.click(
                fn=history_to_rows,
                inputs=[history_state],
                outputs=[history_table],
            )

            # Auto-update table when state changes
            history_state.change(
                fn=history_to_rows,
                inputs=[history_state],
                outputs=[history_table],
            )


if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True,
    )
