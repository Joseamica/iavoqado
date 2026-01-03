"""Word Parser - Extract text and tables from .docx files"""

import io
from dataclasses import dataclass, field
from typing import Any

import pandas as pd
from docx import Document
from docx.table import Table as DocxTable


@dataclass
class TableParsed:
    """Represents a parsed table from Word document"""
    name: str
    df: pd.DataFrame
    sheet_name: str  # Section name or "Document"
    row_count: int
    column_count: int
    columns: list[str]
    dtypes: dict[str, str]
    raw_row_count: int = 0
    rows_filtered: int = 0
    primary_key_column: str | None = None


@dataclass
class ParseResult:
    """Result of parsing a Word document"""
    success: bool
    tables: list[TableParsed] = field(default_factory=list)
    text_content: str | None = None
    entities_found: list[dict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


def clean_column_name(col: str, index: int) -> str:
    """Clean a column name from Word table"""
    if col is None or str(col).strip() == "" or pd.isna(col):
        return f"col_{index}"

    col_str = str(col).strip()
    # Replace newlines with space
    col_str = col_str.replace('\n', ' ').replace('\r', ' ')
    # Collapse multiple spaces
    col_str = ' '.join(col_str.split())
    # Truncate long names
    if len(col_str) > 50:
        col_str = col_str[:50].strip()
    # Remove special chars from start/end
    col_str = col_str.strip('.,;:!?-_')

    return col_str if col_str else f"col_{index}"


def extract_table(table: DocxTable, table_idx: int) -> TableParsed | None:
    """Extract a table from Word document"""
    try:
        # Get all rows
        rows = []
        for row in table.rows:
            row_data = []
            for cell in row.cells:
                # Get text from cell, handling merged cells
                cell_text = cell.text.strip()
                row_data.append(cell_text)
            rows.append(row_data)

        if len(rows) < 2:
            return None

        # First row is headers
        headers = rows[0]
        data_rows = rows[1:]

        # Clean headers
        clean_headers = [clean_column_name(h, i) for i, h in enumerate(headers)]

        # Handle duplicate column names
        seen = {}
        unique_headers = []
        for h in clean_headers:
            if h in seen:
                seen[h] += 1
                unique_headers.append(f"{h}_{seen[h]}")
            else:
                seen[h] = 0
                unique_headers.append(h)

        # Create DataFrame
        df = pd.DataFrame(data_rows, columns=unique_headers)

        # Remove empty rows
        df = df.dropna(how='all')

        # Remove rows that are mostly empty
        non_null_counts = df.notna().sum(axis=1)
        # Also count non-empty strings
        for col in df.columns:
            non_null_counts += (df[col].astype(str).str.strip() != '').astype(int)
        min_non_null = max(2, int(len(df.columns) * 0.3))
        df = df[non_null_counts >= min_non_null]

        if df.empty or len(df) < 1:
            return None

        table_name = f"word_table{table_idx + 1}"

        return TableParsed(
            name=table_name,
            df=df,
            sheet_name="Document",
            row_count=len(df),
            column_count=len(df.columns),
            columns=list(df.columns),
            dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
            raw_row_count=len(rows) - 1,
            rows_filtered=(len(rows) - 1) - len(df),
        )

    except Exception as e:
        return None


def extract_text_from_document(doc: Document) -> str:
    """Extract all text from Word document"""
    text_parts = []

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text:
            # Add formatting hints based on style
            style_name = paragraph.style.name if paragraph.style else ""
            if style_name.startswith("Heading"):
                text = f"\n## {text}\n"
            text_parts.append(text)

    return "\n".join(text_parts)


def extract_lists_and_structure(doc: Document) -> list[dict]:
    """Extract structured content like lists, bullet points"""
    structures = []

    current_list = None
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue

        style_name = paragraph.style.name if paragraph.style else ""

        # Detect list items
        if "List" in style_name or text.startswith(("•", "-", "*", "1.", "2.", "3.")):
            if current_list is None:
                current_list = {"type": "list", "items": []}
            current_list["items"].append(text.lstrip("•-*0123456789. "))
        else:
            if current_list:
                structures.append(current_list)
                current_list = None

    if current_list:
        structures.append(current_list)

    return structures


def parse_word(file_content: bytes, filename: str) -> ParseResult:
    """
    Parse a Word document and extract tables and text.

    Args:
        file_content: Raw bytes of the Word file
        filename: Original filename

    Returns:
        ParseResult with tables and text content
    """
    try:
        doc_file = io.BytesIO(file_content)
        doc = Document(doc_file)

        # Extract tables
        tables = []
        for idx, table in enumerate(doc.tables):
            parsed_table = extract_table(table, idx)
            if parsed_table:
                tables.append(parsed_table)

        # Extract text
        text_content = extract_text_from_document(doc)

        # Extract structured content
        structures = extract_lists_and_structure(doc)

        # Determine content type
        has_tables = len(tables) > 0
        has_text = text_content and len(text_content) > 100

        return ParseResult(
            success=True,
            tables=tables,
            text_content=text_content,
            entities_found=[],  # Could extract entities from text later
            metadata={
                "filename": filename,
                "file_type": "word",
                "tables_extracted": len(tables),
                "text_length": len(text_content) if text_content else 0,
                "structures_found": len(structures),
                "content_type": "tables" if has_tables and not has_text else
                               "text" if has_text and not has_tables else
                               "mixed" if has_tables and has_text else "empty",
            },
        )

    except Exception as e:
        return ParseResult(
            success=False,
            errors=[f"Word parsing error: {str(e)}"],
            metadata={"filename": filename, "file_type": "word"},
        )
