"""CSV Parser - Parse .csv and .tsv files"""

import io
from pathlib import Path
from typing import Any
from dataclasses import dataclass, field
import pandas as pd


@dataclass
class TableParsed:
    """Represents a parsed table from CSV"""
    name: str
    df: pd.DataFrame
    row_count: int
    column_count: int
    columns: list[str]
    dtypes: dict[str, str]


@dataclass
class ParseResult:
    """Result of parsing a CSV file"""
    success: bool
    tables: list[TableParsed] = field(default_factory=list)
    text_content: str | None = None
    entities_found: list[dict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


def parse_csv(file_content: bytes, filename: str) -> ParseResult:
    """
    Parse a CSV/TSV file and extract as a table.

    Args:
        file_content: The raw bytes of the CSV file
        filename: Original filename for metadata

    Returns:
        ParseResult with table and metadata
    """
    try:
        # Determine delimiter based on extension
        is_tsv = filename.lower().endswith(".tsv")
        delimiter = "\t" if is_tsv else ","

        # Try to detect encoding
        content_str = try_decode(file_content)

        # Read CSV from string
        df = pd.read_csv(
            io.StringIO(content_str),
            delimiter=delimiter,
            on_bad_lines="warn",
        )

        # Clean column names
        df.columns = [str(col).strip() for col in df.columns]

        # Create table name from filename
        table_name = sanitize_table_name(Path(filename).stem)

        table = TableParsed(
            name=table_name,
            df=df,
            row_count=len(df),
            column_count=len(df.columns),
            columns=list(df.columns),
            dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
        )

        # Extract text content for potential entity extraction
        text_cols = df.select_dtypes(include=["object"]).columns
        text_content = []
        for col in text_cols:
            text_values = df[col].dropna().astype(str).tolist()
            text_content.extend(text_values)

        return ParseResult(
            success=True,
            tables=[table],
            text_content="\n".join(text_content) if text_content else None,
            metadata={
                "filename": filename,
                "file_type": "csv" if not is_tsv else "tsv",
                "tables_extracted": 1,
                "delimiter": delimiter,
            },
        )

    except Exception as e:
        return ParseResult(
            success=False,
            errors=[str(e)],
            metadata={"filename": filename, "file_type": "csv"},
        )


def try_decode(content: bytes) -> str:
    """Try to decode bytes to string with multiple encodings"""
    encodings = ["utf-8", "latin-1", "cp1252", "iso-8859-1"]
    for encoding in encodings:
        try:
            return content.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            continue
    # Last resort: decode with errors='replace'
    return content.decode("utf-8", errors="replace")


def sanitize_table_name(name: str) -> str:
    """Convert a filename to a valid table name"""
    import re
    sanitized = re.sub(r"[^a-zA-Z0-9_]", "_", name.lower())
    sanitized = re.sub(r"_+", "_", sanitized)
    sanitized = sanitized.strip("_")
    if sanitized and sanitized[0].isdigit():
        sanitized = "t_" + sanitized
    return sanitized or "data"
