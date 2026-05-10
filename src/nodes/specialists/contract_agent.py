from __future__ import annotations

from datetime import date, datetime

from src.graph.state import DocumentState


class ContractAgent:
    """Specialist agent for contract documents."""

    def run(self, state: DocumentState) -> dict:
        entities: dict = state.get("entities", {})

        parties = entities.get("parties") or "Not specified"
        effective_date = entities.get("effective_date") or "Not specified"
        expiry_date = entities.get("expiry_date") or "Not specified"
        value = entities.get("value") or "Not specified"
        obligations = entities.get("obligations") or []
        jurisdiction = entities.get("jurisdiction")

        # Risk flags
        risks: list[str] = []
        if not jurisdiction:
            risks.append("Missing jurisdiction clause")

        # Check expiry proximity
        if expiry_date and expiry_date != "Not specified":
            try:
                exp = datetime.strptime(expiry_date, "%Y-%m-%d").date()
                days_left = (exp - date.today()).days
                if days_left < 0:
                    risks.append(f"Contract EXPIRED {abs(days_left)} days ago")
                elif days_left < 90:
                    risks.append(f"Expiry approaching in {days_left} days")
            except ValueError:
                pass

        if not entities.get("value"):
            risks.append("Contract value not specified")

        # Completeness score
        required_fields = ["parties", "effective_date", "expiry_date", "value", "obligations", "jurisdiction"]
        filled = sum(1 for f in required_fields if entities.get(f))
        completeness = round((filled / len(required_fields)) * 10)

        # Format obligations
        if isinstance(obligations, list):
            obligations_md = "\n".join(f"- {o}" for o in obligations) if obligations else "- Not specified"
        else:
            obligations_md = f"- {obligations}"

        # Format risk flags
        risks_md = (
            "\n".join(f"- ⚠️ {r}" for r in risks)
            if risks
            else "- ✅ No major risks identified"
        )

        # Format parties
        if isinstance(parties, list):
            parties_str = " & ".join(parties)
        else:
            parties_str = str(parties)

        output = f"""## Contract Analysis

**Parties:** {parties_str}
**Term:** {effective_date} → {expiry_date}
**Value:** {value}

**Key Obligations:**
{obligations_md}

**Risk Flags:**
{risks_md}

**Completeness Score:** {completeness}/10"""

        return {
            "specialist_output": output,
            "trace": [f"[ContractAgent] Completeness {completeness}/10 | {len(risks)} risk(s) flagged"],
        }
