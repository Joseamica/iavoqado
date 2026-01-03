"""Image Parser - OCR for scanned documents, tickets, invoices"""

import io
import re
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

# OCR dependencies - may not be installed
try:
    from PIL import Image
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False


@dataclass
class TableParsed:
    """Represents a parsed table from image"""
    name: str
    df: pd.DataFrame
    sheet_name: str
    row_count: int
    column_count: int
    columns: list[str]
    dtypes: dict[str, str]
    raw_row_count: int = 0
    rows_filtered: int = 0
    primary_key_column: str | None = None


@dataclass
class ParseResult:
    """Result of parsing an image"""
    success: bool
    tables: list[TableParsed] = field(default_factory=list)
    text_content: str | None = None
    entities_found: list[dict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


def extract_entities_from_text(text: str) -> list[dict]:
    """Extract business entities from OCR text"""
    entities = []

    # Money amounts (Mexican pesos)
    money_pattern = r'\$[\d,]+\.?\d*|\d+\.\d{2}\s*(?:pesos|MXN|mxn)?'
    for match in re.finditer(money_pattern, text):
        entities.append({
            "type": "money",
            "value": match.group(),
            "position": match.start(),
        })

    # Dates
    date_patterns = [
        r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',  # DD/MM/YYYY or DD-MM-YYYY
        r'\d{1,2}\s+(?:de\s+)?(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)',
    ]
    for pattern in date_patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            entities.append({
                "type": "date",
                "value": match.group(),
                "position": match.start(),
            })

    # RFC (Mexican tax ID)
    rfc_pattern = r'[A-Z&Ñ]{3,4}\d{6}[A-Z0-9]{3}'
    for match in re.finditer(rfc_pattern, text):
        entities.append({
            "type": "rfc",
            "value": match.group(),
            "position": match.start(),
        })

    # Phone numbers
    phone_pattern = r'(?:\+52\s*)?(?:\(?\d{2,3}\)?\s*)?[\d\s-]{7,10}'
    for match in re.finditer(phone_pattern, text):
        value = match.group().strip()
        if len(re.sub(r'\D', '', value)) >= 10:
            entities.append({
                "type": "phone",
                "value": value,
                "position": match.start(),
            })

    return entities


def detect_document_type(text: str) -> str:
    """Detect what type of document this is based on OCR text"""
    text_lower = text.lower()

    # Invoice/Factura
    if any(kw in text_lower for kw in ['factura', 'invoice', 'cfdi', 'folio fiscal']):
        return 'invoice'

    # Receipt/Ticket
    if any(kw in text_lower for kw in ['ticket', 'recibo', 'cuenta', 'total', 'subtotal', 'iva']):
        return 'receipt'

    # Quote/Cotizacion
    if any(kw in text_lower for kw in ['cotizacion', 'cotización', 'presupuesto', 'quote']):
        return 'quote'

    # Contract
    if any(kw in text_lower for kw in ['contrato', 'contract', 'acuerdo', 'convenio']):
        return 'contract'

    # Menu
    if any(kw in text_lower for kw in ['menu', 'menú', 'carta', 'platillos']):
        return 'menu'

    return 'unknown'


def try_extract_table_from_text(text: str) -> pd.DataFrame | None:
    """Try to extract tabular data from OCR text (heuristic approach)"""
    lines = text.strip().split('\n')

    # Look for lines that might be table rows
    # Pattern: values separated by multiple spaces or tabs
    potential_rows = []

    for line in lines:
        # Split by multiple spaces (2+)
        parts = re.split(r'\s{2,}|\t', line.strip())
        if len(parts) >= 2:
            potential_rows.append(parts)

    if len(potential_rows) < 2:
        return None

    # Try to normalize column count
    max_cols = max(len(row) for row in potential_rows)

    # Pad rows to have same length
    normalized_rows = []
    for row in potential_rows:
        while len(row) < max_cols:
            row.append('')
        normalized_rows.append(row[:max_cols])

    # First row might be headers
    headers = [f"col_{i}" for i in range(max_cols)]

    # Check if first row looks like headers (non-numeric)
    first_row = normalized_rows[0]
    if all(not re.match(r'^[\d$.,]+$', cell.strip()) for cell in first_row if cell.strip()):
        headers = [clean_header(h, i) for i, h in enumerate(first_row)]
        normalized_rows = normalized_rows[1:]

    if not normalized_rows:
        return None

    df = pd.DataFrame(normalized_rows, columns=headers)
    df = df.dropna(how='all')

    if df.empty or len(df) < 1:
        return None

    return df


def clean_header(h: str, idx: int) -> str:
    """Clean header string"""
    h = str(h).strip()
    if not h:
        return f"col_{idx}"
    # Remove special chars, collapse spaces
    h = re.sub(r'[^\w\s]', '', h)
    h = ' '.join(h.split())
    return h[:50] if h else f"col_{idx}"


def parse_image(file_content: bytes, filename: str) -> ParseResult:
    """
    Parse an image using OCR to extract text and potentially tables.

    Useful for:
    - Scanned invoices/receipts
    - Photos of tickets
    - Screenshots of data

    Args:
        file_content: Raw bytes of the image
        filename: Original filename

    Returns:
        ParseResult with extracted text and any detected tables
    """
    if not OCR_AVAILABLE:
        return ParseResult(
            success=False,
            errors=["OCR not available. Install pytesseract and Pillow."],
            metadata={"filename": filename, "file_type": "image"},
        )

    try:
        # Open image
        image = Image.open(io.BytesIO(file_content))

        # Get image info
        width, height = image.size
        mode = image.mode

        # Convert to RGB if necessary
        if mode != 'RGB':
            image = image.convert('RGB')

        # Run OCR with Spanish language support
        try:
            # Try with Spanish first
            text = pytesseract.image_to_string(image, lang='spa')
        except Exception:
            # Fall back to English
            text = pytesseract.image_to_string(image, lang='eng')

        if not text or len(text.strip()) < 10:
            return ParseResult(
                success=True,
                tables=[],
                text_content=None,
                metadata={
                    "filename": filename,
                    "file_type": "image",
                    "image_size": f"{width}x{height}",
                    "ocr_result": "no_text_detected",
                },
            )

        # Clean up OCR text
        text = text.strip()

        # Detect document type
        doc_type = detect_document_type(text)

        # Extract entities
        entities = extract_entities_from_text(text)

        # Try to extract table
        tables = []
        df = try_extract_table_from_text(text)
        if df is not None and len(df) > 0:
            table = TableParsed(
                name=f"ocr_{doc_type}",
                df=df,
                sheet_name="OCR",
                row_count=len(df),
                column_count=len(df.columns),
                columns=list(df.columns),
                dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
                raw_row_count=len(df),
                rows_filtered=0,
            )
            tables.append(table)

        return ParseResult(
            success=True,
            tables=tables,
            text_content=text,
            entities_found=entities,
            metadata={
                "filename": filename,
                "file_type": "image",
                "image_size": f"{width}x{height}",
                "document_type": doc_type,
                "text_length": len(text),
                "entities_found": len(entities),
                "tables_extracted": len(tables),
            },
        )

    except Exception as e:
        return ParseResult(
            success=False,
            errors=[f"Image OCR error: {str(e)}"],
            metadata={"filename": filename, "file_type": "image"},
        )
