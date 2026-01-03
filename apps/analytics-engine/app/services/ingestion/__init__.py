"""Ingestion Services - Handle file uploads and incremental data processing"""

from .incremental import IncrementalIngestion, IngestionResult, StructureInfo, TableMatch

__all__ = ["IncrementalIngestion", "IngestionResult", "StructureInfo", "TableMatch"]
