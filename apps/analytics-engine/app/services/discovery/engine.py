"""Discovery Engine - Orchestrates business discovery process"""

import json
import logging
from typing import Any, Optional

from app.services.discovery.vertical_detector import VerticalDetector
from app.services.discovery.schema_builder import SchemaBuilder
from app.services.database import (
    get_data_sources_for_project,
    update_project_schema,
    update_project_status,
)

logger = logging.getLogger(__name__)


class DiscoveryEngine:
    """
    Main orchestrator for business discovery.

    Process:
    1. Collect all parsed data from data sources
    2. Detect business vertical
    3. Build semantic schema
    4. Find relationships between tables
    5. Generate onboarding questions
    """

    def __init__(self, project_id: str):
        self.project_id = project_id
        self.vertical_detector = VerticalDetector()
        self.schema_builder: Optional[SchemaBuilder] = None

    async def run_discovery(self) -> dict[str, Any]:
        """
        Run the full discovery process for a project.

        Returns discovery results including vertical, schema, and questions.
        """
        logger.info(f"Starting discovery for project {self.project_id}")

        # Step 1: Collect all parsed tables from data sources
        data_sources = get_data_sources_for_project(self.project_id)
        all_tables = []
        text_chunks = []

        for ds in data_sources:
            if ds.get("status") != "processed":
                continue

            # Parse tables_extracted JSON
            tables_json = ds.get("tables_extracted")
            if tables_json:
                if isinstance(tables_json, str):
                    tables = json.loads(tables_json)
                else:
                    tables = tables_json
                all_tables.extend(tables)

            # Collect text chunks if available
            # TODO: Get from context_chunks table in Phase 4

        if not all_tables:
            logger.warning(f"No tables found for project {self.project_id}")
            return {
                "status": "no_data",
                "vertical": "unknown",
                "schema": {},
                "questions": [],
            }

        # Step 2: Detect business vertical
        logger.info(f"Detecting vertical for {len(all_tables)} tables")
        vertical_result = await self.vertical_detector.detect_with_llm(
            all_tables, text_chunks
        )
        vertical = vertical_result.get("vertical", "unknown")
        vertical_confidence = vertical_result.get("confidence", 0.0)

        logger.info(f"Detected vertical: {vertical} (confidence: {vertical_confidence})")

        # Step 3: Build semantic schema
        self.schema_builder = SchemaBuilder(vertical=vertical)
        schema = self.schema_builder.build_schema(all_tables)

        # Enhance schema with LLM
        schema = await self.schema_builder.enhance_with_llm(schema)

        # Step 4: Generate onboarding questions
        questions = self._generate_questions(schema, vertical_result)

        # Step 5: Save results to database
        update_project_schema(
            self.project_id,
            schema_registry=schema,
            business_context={
                "vertical": vertical,
                "vertical_confidence": vertical_confidence,
                "vertical_signals": vertical_result.get("signals", []),
            },
        )

        logger.info(f"Discovery complete for project {self.project_id}")

        return {
            "status": "completed",
            "vertical": vertical,
            "vertical_confidence": vertical_confidence,
            "schema": schema,
            "tables_count": len(all_tables),
            "relationships_count": len(schema.get("relationships", [])),
            "questions": questions,
        }

    def _generate_questions(
        self, schema: dict[str, Any], vertical_result: dict[str, Any]
    ) -> list[dict[str, Any]]:
        """Generate onboarding questions based on schema analysis"""
        questions = []

        # Question about vertical confirmation
        vertical = vertical_result.get("vertical", "unknown")
        confidence = vertical_result.get("confidence", 0.0)

        if confidence < 0.8:
            questions.append({
                "id": "confirm_vertical",
                "type": "select",
                "question": f"Detectamos que tu negocio es tipo '{self._vertical_label(vertical)}'. ¿Es correcto?",
                "options": [
                    {"value": "restaurant", "label": "Restaurante / Comida"},
                    {"value": "retail", "label": "Tienda / Retail"},
                    {"value": "services", "label": "Servicios"},
                    {"value": "other", "label": "Otro"},
                ],
                "default": vertical,
                "context": {"detected_vertical": vertical, "confidence": confidence},
            })

        # Questions about ambiguous columns
        tables = schema.get("tables", {})
        for table_name, table_schema in tables.items():
            columns = table_schema.get("columns", {})
            for col_name, col_info in columns.items():
                if col_info.get("semantic") == "unknown":
                    questions.append({
                        "id": f"clarify_{table_name}_{col_name}",
                        "type": "text",
                        "question": f"En la tabla '{table_name}', ¿que representa la columna '{col_name}'?",
                        "context": {
                            "table": table_name,
                            "column": col_name,
                            "dtype": col_info.get("dtype"),
                        },
                    })
                    # Limit questions per table
                    if len([q for q in questions if q["id"].startswith(f"clarify_{table_name}")]) >= 3:
                        break

        # Questions about potential relationships
        relationships = schema.get("relationships", [])
        low_confidence_rels = [r for r in relationships if r.get("confidence", 0) < 0.8]

        for rel in low_confidence_rels[:3]:  # Limit to 3 relationship questions
            questions.append({
                "id": f"confirm_rel_{rel['from_table']}_{rel['to_table']}",
                "type": "confirm",
                "question": (
                    f"¿La columna '{rel['from_column']}' en '{rel['from_table']}' "
                    f"se relaciona con la tabla '{rel['to_table']}'?"
                ),
                "context": rel,
            })

        # Question about main entities
        if vertical == "restaurant":
            questions.append({
                "id": "main_entities",
                "type": "multi_select",
                "question": "¿Cuales de estas entidades manejas en tu negocio?",
                "options": [
                    {"value": "clientes", "label": "Clientes"},
                    {"value": "empleados", "label": "Empleados"},
                    {"value": "proveedores", "label": "Proveedores"},
                    {"value": "inventario", "label": "Inventario"},
                    {"value": "recetas", "label": "Recetas"},
                    {"value": "reservaciones", "label": "Reservaciones"},
                ],
            })

        return questions[:10]  # Limit total questions

    def _vertical_label(self, vertical: str) -> str:
        """Get human-readable label for vertical"""
        labels = {
            "restaurant": "Restaurante / Comida",
            "retail": "Tienda / Retail",
            "services": "Servicios",
        }
        return labels.get(vertical, vertical)


async def run_discovery_for_project(project_id: str) -> dict[str, Any]:
    """Convenience function to run discovery for a project"""
    engine = DiscoveryEngine(project_id)
    return await engine.run_discovery()
