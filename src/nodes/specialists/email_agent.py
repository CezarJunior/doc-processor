from __future__ import annotations

from src.graph.state import DocumentState


_PRIORITY_EMOJI = {
    "high": "🔴 High",
    "medium": "🟡 Medium",
    "low": "🟢 Low",
}

_INTENT_EMOJI = {
    "request": "📋 Request",
    "complaint": "😠 Complaint",
    "information": "ℹ️ Information",
    "follow-up": "🔄 Follow-up",
    "approval": "✅ Approval",
}


class EmailAgent:
    """Specialist agent for email documents."""

    def run(self, state: DocumentState) -> dict:
        entities: dict = state.get("entities", {})

        sender = entities.get("sender") or "Unknown"
        recipient = entities.get("recipient") or "Unknown"
        subject = entities.get("subject") or "No subject"
        intent_raw = (entities.get("intent") or "information").lower()
        action_items = entities.get("action_items") or []
        priority_raw = (entities.get("priority") or "medium").lower()

        intent_display = _INTENT_EMOJI.get(intent_raw, f"📄 {intent_raw.title()}")
        priority_display = _PRIORITY_EMOJI.get(priority_raw, f"🟡 {priority_raw.title()}")

        # Format action items as checkbox list
        if isinstance(action_items, list) and action_items:
            actions_md = "\n".join(f"- [ ] {a}" for a in action_items)
        elif isinstance(action_items, str) and action_items:
            actions_md = f"- [ ] {action_items}"
        else:
            actions_md = "- [ ] No action items identified"

        # Suggested response template
        response_template = (
            f"Hi,\n\n"
            f"Thank you for your email regarding '{subject}'. "
            f"I have reviewed your {intent_raw} and will get back to you shortly.\n\n"
            f"Best regards"
        )

        output = f"""## Email Analysis

**From → To:** {sender} → {recipient}
**Subject:** {subject}
**Intent:** {intent_display}
**Priority:** {priority_display}

**Action Items:**
{actions_md}

**Suggested Response:**
> {response_template}"""

        return {
            "specialist_output": output,
            "trace": [
                f"[EmailAgent] Intent: {intent_raw} | Priority: {priority_raw} | "
                f"{len(action_items) if isinstance(action_items, list) else 1} action item(s)"
            ],
        }
