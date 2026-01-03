"""Excel Parser - Parse .xlsx and .xls files"""

import io
from pathlib import Path
from typing import Any
from dataclasses import dataclass, field
import pandas as pd


@dataclass
class TableParsed:
    """Represents a parsed table from Excel"""
    name: str
    df: pd.DataFrame
    sheet_name: str
    row_count: int
    column_count: int
    columns: list[str]
    dtypes: dict[str, str]
    # New fields for data quality tracking
    raw_row_count: int = 0  # Before cleaning
    rows_filtered: int = 0  # How many were removed
    primary_key_column: str | None = None  # Detected PK column


@dataclass
class ParseResult:
    """Result of parsing an Excel file"""
    success: bool
    tables: list[TableParsed] = field(default_factory=list)
    text_content: str | None = None
    entities_found: list[dict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


def detect_primary_key_column(df: pd.DataFrame) -> str | None:
    """
    Detect which column is most likely to be the primary key/identifier.

    Looks for columns that:
    - Have names like ID, Clave, Codigo, Folio, No, Numero
    - Have high uniqueness (few duplicates)
    - Are not mostly null
    """
    pk_keywords = {
        'id', 'clave', 'codigo', 'código', 'folio', 'numero', 'número',
        'no', 'num', 'key', 'code', 'sku', 'referencia', 'ref'
    }

    best_col = None
    best_score = 0

    for col in df.columns:
        col_lower = str(col).lower().strip()
        score = 0

        # Check if column name matches PK keywords
        for kw in pk_keywords:
            if kw == col_lower or col_lower.startswith(kw) or col_lower.endswith(kw):
                score += 10
                break

        # Check uniqueness (higher = better)
        non_null = df[col].dropna()
        if len(non_null) > 0:
            uniqueness = len(non_null.unique()) / len(non_null)
            score += uniqueness * 5

            # Penalize if mostly null
            null_ratio = df[col].isna().sum() / len(df)
            score -= null_ratio * 3

        if score > best_score:
            best_score = score
            best_col = col

    return best_col if best_score > 5 else None


def clean_dataframe(df: pd.DataFrame, primary_key_col: str | None = None) -> tuple[pd.DataFrame, int]:
    """
    Clean a DataFrame by removing garbage rows.

    Removes:
    1. Rows that are >70% empty
    2. Rows where primary key column is null/empty
    3. Footer/total rows (contain keywords like Total, Suma, etc.)

    Returns:
        Tuple of (cleaned_df, rows_removed)
    """
    original_len = len(df)

    # 1. Remove rows that are mostly empty (>70% null)
    non_null_counts = df.notna().sum(axis=1)
    min_non_null = max(2, int(len(df.columns) * 0.3))  # At least 30% or 2 columns
    df = df[non_null_counts >= min_non_null]

    # 2. Remove rows where primary key is null/empty
    if primary_key_col and primary_key_col in df.columns:
        # Keep rows where PK is not null and not empty string
        mask = df[primary_key_col].notna()
        # Also check for empty strings
        str_mask = df[primary_key_col].astype(str).str.strip() != ''
        df = df[mask & str_mask]

    # 3. Remove footer/total rows
    footer_keywords = {'total', 'suma', 'subtotal', 'gran total', 'totales', 'sum', 'promedio', 'average'}

    # Check first few string columns for footer keywords
    str_cols = df.select_dtypes(include=['object']).columns[:3]
    for col in str_cols:
        if col in df.columns:
            # Create mask for rows that DON'T contain footer keywords
            mask = ~df[col].astype(str).str.lower().str.strip().isin(footer_keywords)
            # Also check if cell starts with footer keyword
            for kw in footer_keywords:
                mask &= ~df[col].astype(str).str.lower().str.strip().str.startswith(kw)
            df = df[mask]

    rows_removed = original_len - len(df)
    return df, rows_removed


def detect_header_row(df_raw: pd.DataFrame, max_rows: int = 15) -> int:
    """
    Detect the header row in a DataFrame by finding a row that looks like column headers.

    Looks for rows where:
    - Most values are non-null strings
    - Values look like column names (not numbers, not dates)
    - Common header keywords are present (ID, Nombre, Fecha, etc.)
    """
    # Common header keywords in Spanish/English
    header_keywords = {
        'id', 'nombre', 'fecha', 'monto', 'total', 'cliente', 'proveedor',
        'empleado', 'concepto', 'descripcion', 'descripción', 'status',
        'estado', 'tipo', 'partida', 'correo', 'email', 'telefono', 'móvil',
        'rfc', 'cantidad', 'precio', 'producto', 'servicio', 'empresa',
        'date', 'name', 'amount', 'customer', 'vendor', 'employee',
    }

    best_row = 0
    best_score = 0

    for row_idx in range(min(max_rows, len(df_raw))):
        row = df_raw.iloc[row_idx]
        non_null = row.dropna()

        if len(non_null) < 2:
            continue

        score = 0
        for val in non_null:
            val_str = str(val).strip().lower()

            # Skip if looks like a number or date
            if val_str.replace('.', '').replace(',', '').isdigit():
                continue
            if 'unnamed' in val_str or val_str.startswith('|'):
                continue

            # Check for header keywords
            for keyword in header_keywords:
                if keyword in val_str:
                    score += 3
                    break
            else:
                # Give some score for non-numeric strings that could be headers
                if len(val_str) > 1 and len(val_str) < 50:
                    score += 1

        if score > best_score:
            best_score = score
            best_row = row_idx

    return best_row


def parse_excel(file_content: bytes, filename: str) -> ParseResult:
    """
    Parse an Excel file and extract all sheets as tables.

    Automatically detects header rows for complex Excel files with title/metadata rows.

    Args:
        file_content: The raw bytes of the Excel file
        filename: Original filename for metadata

    Returns:
        ParseResult with tables and metadata
    """
    try:
        # Read Excel file from bytes
        excel_file = io.BytesIO(file_content)

        # Try to read all sheets
        xl = pd.ExcelFile(excel_file)
        sheet_names = xl.sheet_names

        tables = []
        all_text_content = []

        for sheet_name in sheet_names:
            try:
                # First read without header to detect header row
                df_raw = pd.read_excel(excel_file, sheet_name=sheet_name, header=None, nrows=20)

                # Skip empty sheets
                if df_raw.empty:
                    continue

                # Detect header row
                header_row = detect_header_row(df_raw)

                # Re-read with correct header
                excel_file.seek(0)  # Reset file pointer
                df = pd.read_excel(excel_file, sheet_name=sheet_name, header=header_row)

                # Skip if no data after header
                if df.empty or len(df) < 1:
                    continue

                # Clean column names
                clean_cols = []
                for i, col in enumerate(df.columns):
                    col_str = str(col).strip()
                    # Replace "Unnamed: X" with something more meaningful
                    if col_str.startswith('Unnamed:') or pd.isna(col):
                        col_str = f"col_{i}"
                    else:
                        # Clean problematic characters from column names
                        # 1. Replace newlines with space
                        col_str = col_str.replace('\n', ' ').replace('\r', ' ')
                        # 2. Collapse multiple spaces
                        col_str = ' '.join(col_str.split())
                        # 3. Truncate very long names (keep first 50 chars)
                        if len(col_str) > 50:
                            col_str = col_str[:50].strip()
                        # 4. Remove leading/trailing special chars
                        col_str = col_str.strip('.,;:!?-_')
                    clean_cols.append(col_str)
                df.columns = clean_cols

                # Remove rows that are completely NaN first
                df = df.dropna(how='all')
                raw_row_count = len(df)

                # Detect primary key column
                pk_col = detect_primary_key_column(df)

                # Clean dataframe (remove garbage rows)
                df, rows_removed = clean_dataframe(df, pk_col)

                # Skip if no data after cleaning
                if df.empty or len(df) < 1:
                    continue

                # Create table name from sheet name (sanitize)
                table_name = sanitize_table_name(sheet_name)

                table = TableParsed(
                    name=table_name,
                    df=df,
                    sheet_name=sheet_name,
                    row_count=len(df),
                    column_count=len(df.columns),
                    columns=list(df.columns),
                    dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
                    raw_row_count=raw_row_count,
                    rows_filtered=rows_removed,
                    primary_key_column=pk_col,
                )
                tables.append(table)

                # Extract text content for potential entity extraction
                # Combine all string columns for text analysis
                text_cols = df.select_dtypes(include=["object"]).columns
                for col in text_cols:
                    text_values = df[col].dropna().astype(str).tolist()
                    all_text_content.extend(text_values)

            except Exception as e:
                # Log but continue with other sheets
                continue

        return ParseResult(
            success=True,
            tables=tables,
            text_content="\n".join(all_text_content) if all_text_content else None,
            metadata={
                "filename": filename,
                "file_type": "excel",
                "sheets_found": len(sheet_names),
                "tables_extracted": len(tables),
            },
        )

    except Exception as e:
        return ParseResult(
            success=False,
            errors=[str(e)],
            metadata={"filename": filename, "file_type": "excel"},
        )


def sanitize_table_name(name: str) -> str:
    """Convert a sheet name to a valid table name"""
    # Remove special characters, replace spaces with underscores
    import re
    sanitized = re.sub(r"[^a-zA-Z0-9_]", "_", name.lower())
    # Remove consecutive underscores
    sanitized = re.sub(r"_+", "_", sanitized)
    # Remove leading/trailing underscores
    sanitized = sanitized.strip("_")
    # Ensure it doesn't start with a number
    if sanitized and sanitized[0].isdigit():
        sanitized = "t_" + sanitized
    return sanitized or "sheet"
