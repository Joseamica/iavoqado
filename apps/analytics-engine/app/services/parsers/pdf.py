"""PDF Parser - Extract tables and text from PDF files"""

import io
import re
from dataclasses import dataclass, field
from typing import Any

import pandas as pd
import pdfplumber


@dataclass
class TableParsed:
    """Represents a parsed table from PDF"""
    name: str
    df: pd.DataFrame
    sheet_name: str  # Page number for PDF
    row_count: int
    column_count: int
    columns: list[str]
    dtypes: dict[str, str]
    raw_row_count: int = 0
    rows_filtered: int = 0
    primary_key_column: str | None = None


@dataclass
class ParseResult:
    """Result of parsing a PDF file"""
    success: bool
    tables: list[TableParsed] = field(default_factory=list)
    text_content: str | None = None
    entities_found: list[dict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


def clean_column_name(col: str, index: int) -> str:
    """Clean a column name from PDF table"""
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


def clean_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Clean DataFrame by removing garbage rows"""
    original_len = len(df)

    # Remove rows that are mostly empty (>70% null)
    non_null_counts = df.notna().sum(axis=1)
    min_non_null = max(2, int(len(df.columns) * 0.3))
    df = df[non_null_counts >= min_non_null]

    # Remove completely empty rows
    df = df.dropna(how='all')

    rows_removed = original_len - len(df)
    return df, rows_removed


def extract_tables_from_page(page, page_num: int) -> list[TableParsed]:
    """Extract tables from a single PDF page using pdfplumber"""
    tables = []

    try:
        # Extract tables from page
        page_tables = page.extract_tables()

        for table_idx, table_data in enumerate(page_tables):
            if not table_data or len(table_data) < 2:
                continue

            # First row is typically headers
            headers = table_data[0]
            data_rows = table_data[1:]

            if not data_rows:
                continue

            # Clean headers
            clean_headers = [
                clean_column_name(h, i) for i, h in enumerate(headers)
            ]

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
            try:
                df = pd.DataFrame(data_rows, columns=unique_headers)
            except Exception:
                # If column count doesn't match, try to fix
                max_cols = max(len(row) for row in data_rows)
                while len(unique_headers) < max_cols:
                    unique_headers.append(f"col_{len(unique_headers)}")
                df = pd.DataFrame(data_rows, columns=unique_headers[:max_cols])

            # Clean the dataframe
            raw_count = len(df)
            df, rows_removed = clean_dataframe(df)

            if df.empty or len(df) < 1:
                continue

            # Create table name
            table_name = f"pdf_page{page_num + 1}_table{table_idx + 1}"

            table = TableParsed(
                name=table_name,
                df=df,
                sheet_name=f"Page {page_num + 1}",
                row_count=len(df),
                column_count=len(df.columns),
                columns=list(df.columns),
                dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
                raw_row_count=raw_count,
                rows_filtered=rows_removed,
            )
            tables.append(table)

    except Exception as e:
        # Log but continue
        pass

    return tables


def extract_text_from_page(page) -> str:
    """Extract text content from a PDF page"""
    try:
        text = page.extract_text()
        if text:
            # Clean up the text
            text = text.strip()
            # Remove excessive whitespace
            text = re.sub(r'\n\s*\n', '\n\n', text)
            return text
    except Exception:
        pass
    return ""


def parse_pdf(file_content: bytes, filename: str) -> ParseResult:
    """
    Parse a PDF file and extract tables and text.

    Strategy:
    1. Extract all tables using pdfplumber (good for simple tables)
    2. Extract all text for knowledge base / RAG
    3. Combine results

    Args:
        file_content: Raw bytes of the PDF file
        filename: Original filename

    Returns:
        ParseResult with tables and text content
    """
    try:
        pdf_file = io.BytesIO(file_content)

        all_tables = []
        all_text = []
        total_pages = 0

        with pdfplumber.open(pdf_file) as pdf:
            total_pages = len(pdf.pages)

            for page_num, page in enumerate(pdf.pages):
                # Extract tables
                page_tables = extract_tables_from_page(page, page_num)
                all_tables.extend(page_tables)

                # Extract text
                page_text = extract_text_from_page(page)
                if page_text:
                    all_text.append(f"--- Page {page_num + 1} ---\n{page_text}")

        # Combine all text
        full_text = "\n\n".join(all_text) if all_text else None

        # Determine if this is primarily a table PDF or text PDF
        has_tables = len(all_tables) > 0
        has_text = full_text and len(full_text) > 100

        return ParseResult(
            success=True,
            tables=all_tables,
            text_content=full_text,
            metadata={
                "filename": filename,
                "file_type": "pdf",
                "pages": total_pages,
                "tables_extracted": len(all_tables),
                "text_length": len(full_text) if full_text else 0,
                "content_type": "tables" if has_tables and not has_text else
                               "text" if has_text and not has_tables else
                               "mixed" if has_tables and has_text else "empty",
            },
        )

    except Exception as e:
        return ParseResult(
            success=False,
            errors=[f"PDF parsing error: {str(e)}"],
            metadata={"filename": filename, "file_type": "pdf"},
        )
