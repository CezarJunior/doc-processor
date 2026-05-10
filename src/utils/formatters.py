from __future__ import annotations

import json

from src.graph.state import DocumentState


def _entities_to_markdown_table(entities: dict) -> str:
    """Convert entity dict to a two-column markdown table."""
    if not entities:
        return "_No entities extracted._"

    rows: list[str] = []
    for key, value in entities.items():
        label = key.replace("_", " ").title()
        if value is None:
            display = "_null_"
        elif isinstance(value, list):
            if all(isinstance(v, dict) for v in value):
                display = json.dumps(value, ensure_ascii=False)
            else:
                display = ", ".join(str(v) for v in value)
        elif isinstance(value, dict):
            display = json.dumps(value, ensure_ascii=False)
        else:
            display = str(value)
        rows.append(f"| {label} | {display} |")

    header = "| Field | Value |\n|-------|-------|"
    return header + "\n" + "\n".join(rows)


def format_final_report(state: DocumentState) -> str:
    """Assemble the complete markdown processing report from all state fields."""
    file_name = state.get("file_name", "document.txt")
    doc_type = state.get("doc_type", "unknown")
    confidence = state.get("confidence", 0.0)
    processing_time = state.get("processing_time", 0.0)
    summary = state.get("summary", "_No summary generated._")
    entities = state.get("entities", {})
    specialist_output = state.get("specialist_output", "_No specialist analysis._")
    trace = state.get("trace", [])
    error = state.get("error", "")

    entities_md = _entities_to_markdown_table(entities)
    trace_md = (
        "\n".join(f"{i+1}. {step}" for i, step in enumerate(trace))
        if trace
        else "_No trace recorded._"
    )

    error_section = ""
    if error:
        error_section = f"\n---\n## ⚠️ Error\n{error}\n"

    report = f"""# Document Processing Report

**File:** {file_name} | **Type:** `{doc_type}` ({confidence:.0%} confidence) | **Processed in:** {processing_time:.1f}s

---
## Summary

{summary}

---
## Extracted Data

{entities_md}

---
{specialist_output}

---
## Processing Trace

{trace_md}
{error_section}"""

    return report.strip()
