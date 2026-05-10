from __future__ import annotations

import operator
from typing import Annotated

from typing_extensions import TypedDict


class DocumentState(TypedDict, total=False):
    raw_text: str                              # Original document text
    file_name: str                             # Source filename
    doc_type: str                              # Classified type
    confidence: float                          # Classification confidence 0.0–1.0
    entities: dict                             # Extracted structured data
    summary: str                               # LlamaIndex-generated summary
    specialist_output: str                     # Output from specialist agent (markdown)
    final_report: str                          # Complete formatted report (markdown)
    processing_time: float                     # Total seconds to process
    trace: Annotated[list[str], operator.add]  # Step-by-step execution log
    error: str                                 # Error message if any step fails
