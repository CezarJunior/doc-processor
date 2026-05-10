from __future__ import annotations

from datetime import date, datetime

from src.graph.state import DocumentState


class InvoiceAgent:
    """Specialist agent for invoice documents."""

    def run(self, state: DocumentState) -> dict:
        entities: dict = state.get("entities", {})

        vendor = entities.get("vendor") or "Not specified"
        client = entities.get("client") or "Not specified"
        invoice_number = entities.get("invoice_number") or "N/A"
        issue_date = entities.get("issue_date") or "Not specified"
        due_date = entities.get("due_date") or "Not specified"
        items = entities.get("items") or []
        total_amount = entities.get("total_amount") or "Not specified"
        currency = entities.get("currency") or "USD"

        # Check overdue
        overdue_flag = ""
        if due_date and due_date != "Not specified":
            try:
                due = datetime.strptime(due_date, "%Y-%m-%d").date()
                if due < date.today():
                    overdue_flag = " ⚠️ **OVERDUE**"
            except ValueError:
                pass

        # Build line items table
        if isinstance(items, list) and items:
            table_rows = []
            for item in items:
                if isinstance(item, dict):
                    desc = item.get("description", item.get("name", "Item"))
                    qty = item.get("quantity", item.get("qty", 1))
                    unit = item.get("unit_price", item.get("price", "N/A"))
                    total = item.get("total", item.get("amount", "N/A"))
                    table_rows.append(f"| {desc} | {qty} | {unit} | {total} |")
                else:
                    table_rows.append(f"| {item} | — | — | — |")
            items_table = (
                "| Description | Qty | Unit Price | Total |\n"
                "|-------------|-----|-----------|-------|\n"
                + "\n".join(table_rows)
            )
        else:
            items_table = (
                "| Description | Qty | Unit Price | Total |\n"
                "|-------------|-----|-----------|-------|\n"
                "| No line items extracted | — | — | — |"
            )

        # Validation checks
        required = {
            "vendor": entities.get("vendor"),
            "client": entities.get("client"),
            "invoice_number": entities.get("invoice_number"),
            "due_date": entities.get("due_date"),
            "total_amount": entities.get("total_amount"),
        }
        validations = "\n".join(
            f"- {'✅' if v else '❌'} {k.replace('_', ' ').title()}"
            for k, v in required.items()
        )

        output = f"""## Invoice Analysis

**Vendor → Client:** {vendor} → {client}
**Invoice #:** {invoice_number}
**Issue Date:** {issue_date}
**Amount Due:** {currency} {total_amount}
**Due Date:** {due_date}{overdue_flag}

**Line Items:**
{items_table}

**Validation:**
{validations}"""

        return {
            "specialist_output": output,
            "trace": [f"[InvoiceAgent] Invoice #{invoice_number} | Amount: {currency} {total_amount}{' | OVERDUE' if overdue_flag else ''}"],
        }
