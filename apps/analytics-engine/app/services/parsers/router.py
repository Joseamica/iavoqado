"""Parser router - Routes files to appropriate parser based on type"""

from dataclasses import dataclass, field
from typing import Any
import pandas as pd

from .excel import parse_excel, ParseResult as ExcelParseResult
from .csv_parser import parse_csv, ParseResult as CSVParseResult
from .pdf import parse_pdf, ParseResult as PDFParseResult
from .word import parse_word, ParseResult as WordParseResult
from .image import parse_image, ParseResult as ImageParseResult


@dataclass
class TableParsed:
    """Unified table representation across all parsers"""
    name: str
    df: pd.DataFrame
    row_count: int
    column_count: int
    columns: list[str]
    dtypes: dict[str, str]
    source_info: dict[str, Any] = field(default_factory=dict)


@dataclass
class ParseResult:
    """Unified result from parsing any file type"""
    success: bool
    file_type: str
    tables: list[TableParsed] = field(default_factory=list)
    text_content: str | None = None
    entities_found: list[dict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


def parse_file(file_content: bytes, filename: str, file_type: str) -> ParseResult:
    """
    Route a file to the appropriate parser based on its type.

    Args:
        file_content: Raw bytes of the file
        filename: Original filename
        file_type: Type of file (excel, csv, pdf, word, image, text)

    Returns:
        ParseResult with tables, text content, entities, and metadata
    """
    parsers = {
        "excel": _parse_excel,
        "csv": _parse_csv,
        "pdf": _parse_pdf,
        "word": _parse_word,
        "image": _parse_image,
        "text": _parse_text,
    }

    parser = parsers.get(file_type)
    if not parser:
        return ParseResult(
            success=False,
            file_type=file_type,
            errors=[f"Unknown file type: {file_type}"],
            metadata={"filename": filename},
        )

    return parser(file_content, filename)


def _parse_excel(file_content: bytes, filename: str) -> ParseResult:
    """Parse Excel file and convert to unified format"""
    result = parse_excel(file_content, filename)

    tables = [
        TableParsed(
            name=t.name,
            df=t.df,
            row_count=t.row_count,
            column_count=t.column_count,
            columns=t.columns,
            dtypes=t.dtypes,
            source_info={"sheet_name": t.sheet_name},
        )
        for t in result.tables
    ]

    return ParseResult(
        success=result.success,
        file_type="excel",
        tables=tables,
        text_content=result.text_content,
        entities_found=result.entities_found,
        errors=result.errors,
        metadata=result.metadata,
    )


def _parse_csv(file_content: bytes, filename: str) -> ParseResult:
    """Parse CSV file and convert to unified format"""
    result = parse_csv(file_content, filename)

    tables = [
        TableParsed(
            name=t.name,
            df=t.df,
            row_count=t.row_count,
            column_count=t.column_count,
            columns=t.columns,
            dtypes=t.dtypes,
        )
        for t in result.tables
    ]

    return ParseResult(
        success=result.success,
        file_type="csv",
        tables=tables,
        text_content=result.text_content,
        entities_found=result.entities_found,
        errors=result.errors,
        metadata=result.metadata,
    )


# Phase 1B parsers - PDF, Word, Image OCR
def _parse_pdf(file_content: bytes, filename: str) -> ParseResult:
    """Parse PDF file and convert to unified format"""
    result = parse_pdf(file_content, filename)

    tables = [
        TableParsed(
            name=t.name,
            df=t.df,
            row_count=t.row_count,
            column_count=t.column_count,
            columns=t.columns,
            dtypes=t.dtypes,
            source_info={"sheet_name": t.sheet_name, "page": t.sheet_name},
        )
        for t in result.tables
    ]

    return ParseResult(
        success=result.success,
        file_type="pdf",
        tables=tables,
        text_content=result.text_content,
        entities_found=result.entities_found,
        errors=result.errors,
        metadata=result.metadata,
    )


def _parse_word(file_content: bytes, filename: str) -> ParseResult:
    """Parse Word document and convert to unified format"""
    result = parse_word(file_content, filename)

    tables = [
        TableParsed(
            name=t.name,
            df=t.df,
            row_count=t.row_count,
            column_count=t.column_count,
            columns=t.columns,
            dtypes=t.dtypes,
            source_info={"sheet_name": t.sheet_name},
        )
        for t in result.tables
    ]

    return ParseResult(
        success=result.success,
        file_type="word",
        tables=tables,
        text_content=result.text_content,
        entities_found=result.entities_found,
        errors=result.errors,
        metadata=result.metadata,
    )


def _parse_image(file_content: bytes, filename: str) -> ParseResult:
    """Parse image using OCR and convert to unified format"""
    result = parse_image(file_content, filename)

    tables = [
        TableParsed(
            name=t.name,
            df=t.df,
            row_count=t.row_count,
            column_count=t.column_count,
            columns=t.columns,
            dtypes=t.dtypes,
            source_info={"sheet_name": t.sheet_name, "ocr": True},
        )
        for t in result.tables
    ]

    return ParseResult(
        success=result.success,
        file_type="image",
        tables=tables,
        text_content=result.text_content,
        entities_found=result.entities_found,
        errors=result.errors,
        metadata=result.metadata,
    )


def _parse_text(file_content: bytes, filename: str) -> ParseResult:
    """Plain text parsing"""
    try:
        # Decode text content with multiple encodings
        text = None
        for encoding in ["utf-8", "latin-1", "cp1252"]:
            try:
                text = file_content.decode(encoding)
                break
            except UnicodeDecodeError:
                continue

        if text is None:
            text = file_content.decode("utf-8", errors="replace")

        return ParseResult(
            success=True,
            file_type="text",
            text_content=text,
            metadata={"filename": filename, "length": len(text)},
        )
    except Exception as e:
        return ParseResult(
            success=False,
            file_type="text",
            errors=[str(e)],
            metadata={"filename": filename},
        )
