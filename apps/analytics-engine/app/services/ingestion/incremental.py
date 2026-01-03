"""Incremental Ingestion Service - Handle re-uploads and data deduplication"""

import hashlib
import json
from dataclasses import dataclass, field
from typing import Literal, Optional, Any
import pandas as pd
import logging

from app.services.database import (
    DatabaseService,
    get_project,
    get_data_sources_for_project,
)
from app.services.parsers.router import parse_file

logger = logging.getLogger(__name__)


@dataclass
class StructureInfo:
    """Represents the structure of a parsed file"""
    columns: list[str]
    dtypes: dict[str, str]
    row_count: int
    date_column: Optional[str] = None
    date_range: Optional[tuple[str, str]] = None
    suggested_name: str = "unknown"


@dataclass
class TableMatch:
    """Match result between file structure and existing table"""
    table: str
    confidence: float
    matching_columns: list[str]
    missing_columns: list[str]
    extra_columns: list[str]


@dataclass
class IngestionResult:
    """Result of incremental ingestion"""
    status: Literal['processed', 'skipped', 'needs_confirmation', 'error']
    action: Optional[Literal['append', 'replace', 'new_table']] = None
    table: Optional[str] = None
    rows_affected: int = 0
    message: Optional[str] = None
    options: Optional[list[dict]] = field(default_factory=list)
    file_hash: Optional[str] = None
    file_size: Optional[int] = None
    structure_hash: Optional[str] = None
    date_range_start: Optional[str] = None
    date_range_end: Optional[str] = None
    # Phase 1B: Text content and metadata for non-tabular documents
    text_content: Optional[str] = None
    metadata: Optional[dict] = None
    tables_extracted: Optional[list[dict]] = None


class IncrementalIngestion:
    """Service for processing re-uploads with deduplication"""

    def __init__(self, project_id: str):
        self.project_id = project_id
        self.schema_registry = self._load_schema_registry()

    def _load_schema_registry(self) -> dict[str, Any]:
        """Load schema registry from project"""
        project = get_project(self.project_id)
        if not project:
            return {"tables": {}, "relationships": []}

        schema = project.get("schema_registry")
        if schema and isinstance(schema, str):
            try:
                return json.loads(schema)
            except json.JSONDecodeError:
                return {"tables": {}, "relationships": []}
        return schema or {"tables": {}, "relationships": []}

    def compute_file_hash(self, file_content: bytes) -> str:
        """Compute SHA256 hash of file content"""
        sha256 = hashlib.sha256()
        sha256.update(file_content)
        return sha256.hexdigest()

    def compute_structure_hash(self, columns: list[str], dtypes: dict[str, str]) -> str:
        """Compute hash of table structure for matching"""
        # Sort columns and normalize dtypes for consistent hashing
        normalized = sorted([
            (c.lower().strip(), str(dtypes.get(c, "")).lower())
            for c in columns
        ])
        structure_str = json.dumps(normalized, sort_keys=True)
        return hashlib.md5(structure_str.encode()).hexdigest()

    async def is_exact_duplicate(self, file_hash: str) -> Optional[dict]:
        """Check if exact file was already uploaded"""
        existing = DatabaseService.execute(
            """SELECT * FROM data_sources
               WHERE project_id = ? AND file_hash = ? AND status <> 'failed'
               ORDER BY created_at DESC LIMIT 1""",
            (self.project_id, file_hash)
        )
        return existing[0] if existing else None

    def analyze_structure(self, parsed_tables: list) -> Optional[StructureInfo]:
        """Analyze structure of parsed file"""
        if not parsed_tables:
            return None

        # Use first/main table for structure
        table = parsed_tables[0]

        # Detect date column and range
        date_column, date_range = self._detect_date_info(table)

        return StructureInfo(
            columns=table.columns,
            dtypes=table.dtypes,
            row_count=table.row_count,
            date_column=date_column,
            date_range=date_range,
            suggested_name=table.name,
        )

    def _detect_date_info(self, table) -> tuple[Optional[str], Optional[tuple[str, str]]]:
        """Detect date column and extract date range"""
        date_keywords = ['fecha', 'date', 'created', 'timestamp', 'dia', 'day', 'venta', 'registro']

        date_column = None
        for col in table.columns:
            col_lower = col.lower()
            # Check if column name contains date keyword
            if any(kw in col_lower for kw in date_keywords):
                date_column = col
                break
            # Also check dtype
            dtype_str = str(table.dtypes.get(col, '')).lower()
            if 'datetime' in dtype_str or 'date' in dtype_str:
                date_column = col
                break

        if not date_column or table.df is None:
            return None, None

        try:
            # Convert to datetime and get min/max
            dates = pd.to_datetime(table.df[date_column], errors='coerce')
            valid_dates = dates.dropna()
            if len(valid_dates) == 0:
                return date_column, None

            min_date = valid_dates.min().strftime('%Y-%m-%d')
            max_date = valid_dates.max().strftime('%Y-%m-%d')
            return date_column, (min_date, max_date)
        except Exception as e:
            logger.warning(f"Error detecting date range: {e}")
            return date_column, None

    def find_matching_tables(self, structure: StructureInfo) -> list[TableMatch]:
        """Find existing tables that match the file structure"""
        matches = []
        tables = self.schema_registry.get("tables", {})

        if not tables:
            return []

        # Normalize file columns
        file_columns = set(c.lower().strip() for c in structure.columns)

        for table_name, table_schema in tables.items():
            table_cols = table_schema.get("columns", {})
            if not table_cols:
                continue

            # Normalize table columns
            table_columns = set(c.lower().strip() for c in table_cols.keys())

            # Calculate Jaccard similarity
            intersection = file_columns & table_columns
            union = file_columns | table_columns

            if len(union) == 0:
                continue

            similarity = len(intersection) / len(union)

            # Only include if at least 50% overlap
            if similarity >= 0.5:
                matches.append(TableMatch(
                    table=table_name,
                    confidence=similarity,
                    matching_columns=list(intersection),
                    missing_columns=list(table_columns - file_columns),
                    extra_columns=list(file_columns - table_columns),
                ))

        # Sort by confidence descending
        matches.sort(key=lambda m: m.confidence, reverse=True)
        return matches

    def _ranges_overlap(
        self,
        new_range: Optional[tuple[str, str]],
        existing_range: Optional[tuple[str, str]]
    ) -> bool:
        """Check if two date ranges overlap"""
        if not new_range or not existing_range:
            return False

        new_start, new_end = new_range
        exist_start, exist_end = existing_range

        # Ranges overlap if start1 <= end2 AND start2 <= end1
        return new_start <= exist_end and exist_start <= new_end

    async def get_table_date_range(self, table_name: str) -> Optional[tuple[str, str]]:
        """Get date range of existing data in a table from data sources"""
        data_sources = get_data_sources_for_project(self.project_id)

        min_date = None
        max_date = None

        for ds in data_sources:
            if ds.get("target_table") == table_name:
                ds_start = ds.get("date_range_start")
                ds_end = ds.get("date_range_end")

                if ds_start:
                    if not min_date or ds_start < min_date:
                        min_date = ds_start
                if ds_end:
                    if not max_date or ds_end > max_date:
                        max_date = ds_end

        if min_date and max_date:
            return (min_date, max_date)
        return None

    async def process_file(
        self,
        file_content: bytes,
        filename: str,
        file_type: str
    ) -> IngestionResult:
        """
        Main entry point for processing an uploaded file.

        Returns IngestionResult with status and any options for user confirmation.
        """
        file_size = len(file_content)
        file_hash = self.compute_file_hash(file_content)

        logger.info(f"Processing file: {filename}, size: {file_size}, hash: {file_hash[:16]}...")

        # Step 1: Check for exact duplicate
        duplicate = await self.is_exact_duplicate(file_hash)
        if duplicate:
            return IngestionResult(
                status='skipped',
                message=f"El archivo '{filename}' ya fue subido anteriormente ({duplicate.get('original_filename')}).",
                file_hash=file_hash,
                file_size=file_size,
            )

        # Step 2: Parse the file
        try:
            parsed_result = parse_file(file_content, filename, file_type)
        except Exception as e:
            logger.error(f"Error parsing file: {e}")
            return IngestionResult(
                status='error',
                message=f"Error al procesar el archivo: {str(e)}",
                file_hash=file_hash,
                file_size=file_size,
            )

        if not parsed_result.success:
            return IngestionResult(
                status='error',
                message=f"No se pudo procesar el archivo: {', '.join(parsed_result.errors) if parsed_result.errors else 'Error desconocido'}",
                file_hash=file_hash,
                file_size=file_size,
            )

        # Build metadata and tables info
        metadata = parsed_result.metadata or {}
        metadata["file_type"] = parsed_result.file_type
        metadata["text_length"] = len(parsed_result.text_content) if parsed_result.text_content else 0

        tables_info = [
            {
                "name": t.name,
                "columns": t.columns,
                "row_count": t.row_count,
                "dtypes": t.dtypes,
            }
            for t in parsed_result.tables
        ] if parsed_result.tables else []

        # Handle text-only documents (no tables but has text content)
        if not parsed_result.tables:
            if parsed_result.text_content:
                # Document has text but no tables - valid for knowledge base
                logger.info(f"File {filename} has text content only (no tables) - storing for knowledge base")
                return IngestionResult(
                    status='processed',
                    action='new_table',
                    table=f"text_{filename.replace('.', '_')}",
                    rows_affected=0,
                    message=f"Documento de texto procesado ({len(parsed_result.text_content)} caracteres). Se usara para base de conocimiento.",
                    file_hash=file_hash,
                    file_size=file_size,
                    text_content=parsed_result.text_content,
                    metadata=metadata,
                    tables_extracted=[],
                )
            else:
                return IngestionResult(
                    status='error',
                    message="No se encontro contenido en el archivo (sin tablas ni texto).",
                    file_hash=file_hash,
                    file_size=file_size,
                )

        # Step 3: Analyze structure
        structure = self.analyze_structure(parsed_result.tables)
        if not structure:
            return IngestionResult(
                status='error',
                message="No se encontraron tablas en el archivo.",
                file_hash=file_hash,
                file_size=file_size,
            )

        structure_hash = self.compute_structure_hash(structure.columns, structure.dtypes)

        # Step 4: Find matching tables
        matches = self.find_matching_tables(structure)

        date_start = structure.date_range[0] if structure.date_range else None
        date_end = structure.date_range[1] if structure.date_range else None

        logger.info(f"Found {len(matches)} matching tables for {filename}")

        # Step 5: Determine action
        if len(matches) == 0:
            # No match - will create new table
            return IngestionResult(
                status='processed',
                action='new_table',
                table=structure.suggested_name,
                rows_affected=structure.row_count,
                message=f"Se creara nueva tabla '{structure.suggested_name}' con {structure.row_count} registros.",
                file_hash=file_hash,
                file_size=file_size,
                structure_hash=structure_hash,
                date_range_start=date_start,
                date_range_end=date_end,
                text_content=parsed_result.text_content,
                metadata=metadata,
                tables_extracted=tables_info,
            )

        if len(matches) == 1 and matches[0].confidence > 0.9:
            # Clear single match with high confidence - auto append/replace
            target_table = matches[0].table
            existing_range = await self.get_table_date_range(target_table)

            if self._ranges_overlap(structure.date_range, existing_range):
                action: Literal['append', 'replace'] = 'replace'
                message = f"Se reemplazaran datos en '{target_table}' del {date_start} al {date_end} ({structure.row_count} registros)."
            else:
                action = 'append'
                message = f"Se agregaran {structure.row_count} registros a '{target_table}'."

            return IngestionResult(
                status='processed',
                action=action,
                table=target_table,
                rows_affected=structure.row_count,
                message=message,
                file_hash=file_hash,
                file_size=file_size,
                structure_hash=structure_hash,
                date_range_start=date_start,
                date_range_end=date_end,
                text_content=parsed_result.text_content,
                metadata=metadata,
                tables_extracted=tables_info,
            )

        # Ambiguous - needs user confirmation
        options = [
            {
                'action': 'append',
                'table': m.table,
                'confidence': round(m.confidence * 100),
                'description': f"Agregar a '{m.table}' ({round(m.confidence * 100)}% similar)",
                'matching_columns': len(m.matching_columns),
                'missing_columns': m.missing_columns[:3],
            }
            for m in matches[:5]  # Limit to top 5
        ]

        options.append({
            'action': 'new_table',
            'table': structure.suggested_name,
            'confidence': 100,
            'description': f"Crear nueva tabla '{structure.suggested_name}'",
        })

        return IngestionResult(
            status='needs_confirmation',
            message=f"Se encontraron {len(matches)} tablas similares. Por favor selecciona una opcion.",
            options=options,
            file_hash=file_hash,
            file_size=file_size,
            structure_hash=structure_hash,
            date_range_start=date_start,
            date_range_end=date_end,
            text_content=parsed_result.text_content,
            metadata=metadata,
            tables_extracted=tables_info,
        )

    async def confirm_action(
        self,
        data_source_id: str,
        action: Literal['append', 'replace', 'new_table'],
        target_table: Optional[str] = None,
    ) -> IngestionResult:
        """
        Confirm user's choice for ambiguous uploads.
        Execute the selected action.
        """
        # Get the data source
        ds = DatabaseService.execute_one(
            "SELECT * FROM data_sources WHERE id = ?",
            (data_source_id,)
        )

        if not ds:
            return IngestionResult(
                status='error',
                message="Archivo no encontrado.",
            )

        # Update the data source with confirmed action
        DatabaseService.execute_write(
            """UPDATE data_sources
               SET status = 'processed',
                   action_taken = ?,
                   target_table = ?,
                   needs_confirmation = 0
               WHERE id = ?""",
            (action.upper(), target_table or ds.get('original_filename', 'unknown'), data_source_id)
        )

        if action == 'new_table':
            message = f"Se creara nueva tabla '{target_table or ds.get('original_filename')}'."
        elif action == 'append':
            message = f"Los datos se agregaran a '{target_table}'."
        else:  # replace
            message = f"Los datos reemplazaran el rango de fechas en '{target_table}'."

        return IngestionResult(
            status='processed',
            action=action,
            table=target_table,
            message=message,
        )
