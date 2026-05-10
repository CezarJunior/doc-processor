from __future__ import annotations

from src.graph.state import DocumentState


class ReportAgent:
    """Specialist agent for business report documents."""

    def run(self, state: DocumentState) -> dict:
        entities: dict = state.get("entities", {})
        summary: str = state.get("summary", "")

        title = entities.get("title") or "Untitled Report"
        author = entities.get("author") or "Unknown"
        period = entities.get("period") or "Not specified"
        key_metrics = entities.get("key_metrics") or {}
        findings = entities.get("findings") or []
        recommendations = entities.get("recommendations") or []

        # Build metrics table
        if isinstance(key_metrics, dict) and key_metrics:
            metrics_rows = "\n".join(
                f"| {k} | {v} |" for k, v in key_metrics.items()
            )
            metrics_table = f"| Metric | Value |\n|--------|-------|\n{metrics_rows}"
        elif isinstance(key_metrics, list) and key_metrics:
            rows = []
            for m in key_metrics:
                if isinstance(m, dict):
                    k = m.get("metric", m.get("name", "—"))
                    v = m.get("value", "—")
                    rows.append(f"| {k} | {v} |")
                else:
                    rows.append(f"| {m} | — |")
            metrics_table = f"| Metric | Value |\n|--------|-------|\n" + "\n".join(rows)
        else:
            metrics_table = "| No metrics extracted | — |"

        # Format findings
        if isinstance(findings, list) and findings:
            findings_md = "\n".join(f"{i+1}. {f}" for i, f in enumerate(findings))
        else:
            findings_md = "1. No findings extracted"

        # Format recommendations
        if isinstance(recommendations, list) and recommendations:
            recs_md = "\n".join(f"{i+1}. {r}" for i, r in enumerate(recommendations))
        else:
            recs_md = "1. No recommendations extracted"

        # Executive briefing from summary
        briefing_sentences = summary.split(". ")[:2]
        briefing = ". ".join(briefing_sentences).strip()
        if briefing and not briefing.endswith("."):
            briefing += "."

        output = f"""## Report Analysis

**Title:** {title}
**Author:** {author}
**Period:** {period}

**Key Metrics:**
{metrics_table}

**Top Findings:**
{findings_md}

**Recommendations:**
{recs_md}

**Executive Briefing:**
{briefing or "See summary above."}"""

        return {
            "specialist_output": output,
            "trace": [
                f"[ReportAgent] Report: '{title}' | Period: {period} | "
                f"{len(findings) if isinstance(findings, list) else 0} findings"
            ],
        }
