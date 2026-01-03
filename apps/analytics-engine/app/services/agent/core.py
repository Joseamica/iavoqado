"""Agent Core - Main AI Business Agent implementation"""

import json
import logging
from typing import Any, Optional

import duckdb
import pandas as pd

from app.services.llm.client import llm_client
from app.services.database import (
    get_project,
    get_data_sources_for_project,
)
from app.services.storage import download_file
from app.services.parsers.router import parse_file

logger = logging.getLogger(__name__)


class Agent:
    """
    IAvoqado AI Business Agent.

    This is NOT a simple Text-to-SQL system.
    It's a multi-step reasoning agent that:
    1. Understands the query (entities, claims, goal)
    2. Plans execution steps
    3. Executes tools (SQL, Knowledge, Stats)
    4. Reasons about results
    5. Synthesizes response with recommendations

    Must be able to answer:
    "Ana mi mejor clienta dejó de venir, ¿por qué?"
    """

    def __init__(self, project_id: str):
        self.project_id = project_id
        self.project = None
        self.schema = None
        self.business_context = None
        self.db = None  # DuckDB connection
        self._data_loaded = False

    async def _load_project_data(self):
        """Load project schema and data into memory"""
        if self._data_loaded:
            return

        # Get project info
        self.project = get_project(self.project_id)
        if not self.project:
            raise ValueError(f"Project not found: {self.project_id}")

        # Parse schema and context
        schema_json = self.project.get("schema_registry")
        if schema_json:
            self.schema = json.loads(schema_json) if isinstance(schema_json, str) else schema_json

        context_json = self.project.get("business_context")
        if context_json:
            self.business_context = json.loads(context_json) if isinstance(context_json, str) else context_json

        # Initialize DuckDB
        self.db = duckdb.connect(":memory:")

        # Load data from data sources
        data_sources = get_data_sources_for_project(self.project_id)
        for ds in data_sources:
            if ds.get("status") != "processed":
                continue

            try:
                # Download and parse file
                storage_path = ds.get("storage_path")
                if not storage_path:
                    continue

                file_content = download_file(storage_path)
                result = parse_file(
                    file_content,
                    ds.get("original_filename", "unknown"),
                    ds.get("file_type", "unknown"),
                )

                if result.success:
                    for table in result.tables:
                        # Register DataFrame as DuckDB table
                        table_name = self._normalize_name(table.name)
                        self.db.register(table_name, table.df)
                        logger.info(f"Loaded table {table_name} with {len(table.df)} rows")

            except Exception as e:
                logger.error(f"Error loading data source {ds.get('id')}: {e}")

        self._data_loaded = True

    def _normalize_name(self, name: str) -> str:
        """Normalize table/column name for SQL"""
        import re
        name = re.sub(r"\.(xlsx?|csv|pdf)$", "", name, flags=re.IGNORECASE)
        name = re.sub(r"[^a-zA-Z0-9_]", "_", name.lower())
        name = re.sub(r"_+", "_", name).strip("_")
        return name or "table"

    async def query(
        self, question: str, conversation_id: Optional[str] = None
    ) -> dict[str, Any]:
        """
        Process a user query and return a comprehensive response.

        Steps:
        1. Load data
        2. Generate SQL based on question and schema
        3. Execute SQL
        4. Synthesize response
        """
        try:
            # Load project data
            await self._load_project_data()

            if not self.schema or not self.schema.get("tables"):
                return {
                    "answer": "No hay datos cargados en el proyecto. Por favor sube algunos archivos primero.",
                    "question_type": "error",
                }

            # Step 1: Generate SQL
            sql, question_type = await self._generate_sql(question)

            if not sql:
                return {
                    "answer": "No pude entender tu pregunta. Por favor intenta ser mas especifico.",
                    "question_type": "unknown",
                }

            # Step 2: Execute SQL
            try:
                result_df = self.db.execute(sql).fetchdf()
                result_data = result_df.to_dict(orient="records")
            except Exception as e:
                logger.error(f"SQL execution error: {e}")
                # Try to fix and retry
                return {
                    "answer": f"Hubo un error ejecutando la consulta. Por favor intenta de otra forma.\n\nError: {str(e)}",
                    "question_type": question_type,
                    "generated_sql": sql,
                }

            # Step 3: Synthesize response
            answer = await self._synthesize_response(question, sql, result_data, question_type)

            return {
                "answer": answer,
                "question_type": question_type,
                "generated_sql": sql,
                "result": result_data,
                "model_used": "gpt-5-mini",
            }

        except Exception as e:
            logger.exception(f"Agent query error: {e}")
            return {
                "answer": f"Ocurrio un error procesando tu pregunta: {str(e)}",
                "question_type": "error",
            }

    def _get_relevant_tables(self, question: str) -> list[str]:
        """
        Identify which tables are relevant to the question using keyword matching.
        This is a fast, deterministic filter before sending to LLM.
        """
        question_lower = question.lower()
        all_tables = list(self.schema.get("tables", {}).keys())

        # Keywords that map to common table types
        table_keywords = {
            "cliente": ["cliente", "clientes", "customer", "customers", "comprador"],
            "empleado": ["empleado", "empleados", "employee", "employees", "trabajador", "personal", "staff"],
            "venta": ["venta", "ventas", "sale", "sales", "vendido", "ingreso", "ingresos"],
            "producto": ["producto", "productos", "product", "products", "item", "articulo"],
            "inventario": ["inventario", "stock", "inventory", "almacen"],
            "proveedor": ["proveedor", "proveedores", "supplier", "vendor"],
            "gasto": ["gasto", "gastos", "egreso", "egresos", "expense", "costo"],
            "pago": ["pago", "pagos", "payment", "cobro"],
            "factura": ["factura", "facturas", "invoice", "recibo"],
            "orden": ["orden", "ordenes", "order", "pedido"],
        }

        # Score each table based on keyword matches
        scored_tables = []
        for table_name in all_tables:
            score = 0
            table_lower = table_name.lower()

            # Direct table name match in question
            if table_lower in question_lower or table_lower.rstrip('s') in question_lower:
                score += 10

            # Check keyword matches
            for keyword_group, keywords in table_keywords.items():
                if any(kw in question_lower for kw in keywords):
                    if any(kw in table_lower for kw in keywords):
                        score += 5
                    # Partial match
                    elif keyword_group in table_lower:
                        score += 3

            # Check column names for relevance
            table_info = self.schema["tables"].get(table_name, {})
            for col_name in table_info.get("columns", {}).keys():
                col_lower = col_name.lower()
                if col_lower in question_lower:
                    score += 2

            scored_tables.append((table_name, score))

        # Sort by score descending
        scored_tables.sort(key=lambda x: x[1], reverse=True)

        # Take tables with score > 0, or top 5 if none matched
        relevant = [t[0] for t in scored_tables if t[1] > 0]

        if not relevant:
            # Fallback: take top 5 tables by row count or alphabetically
            relevant = all_tables[:5]

        # Always limit to max 8 tables to keep prompt manageable
        return relevant[:8]

    async def _generate_sql(self, question: str) -> tuple[Optional[str], str]:
        """Generate SQL query based on the question and schema"""
        logger.info(f"Generating SQL for question: {question}")
        all_tables = list(self.schema.get('tables', {}).keys()) if self.schema else []
        logger.info(f"Schema tables ({len(all_tables)}): {all_tables}")

        # Filter to relevant tables to keep prompt size manageable
        if len(all_tables) > 8:
            relevant_tables = self._get_relevant_tables(question)
            logger.info(f"Filtered to relevant tables ({len(relevant_tables)}): {relevant_tables}")
        else:
            relevant_tables = all_tables

        # Build schema description for LLM (only relevant tables)
        # Limit columns per table to keep prompt size manageable
        MAX_COLUMNS_PER_TABLE = 20

        schema_desc = []
        for table_name in relevant_tables:
            table_info = self.schema.get("tables", {}).get(table_name, {})
            columns = table_info.get("columns", {})
            col_desc = []
            col_count = 0
            for col_name, col_info in columns.items():
                # Skip generic/numbered columns that aren't useful
                if col_name.isdigit() or col_name.startswith("col_"):
                    continue
                semantic = col_info.get("semantic", "unknown")
                dtype = col_info.get("type", "string")
                col_desc.append(f"  - {col_name} ({dtype}, {semantic})")
                col_count += 1
                if col_count >= MAX_COLUMNS_PER_TABLE:
                    col_desc.append(f"  - ... ({len(columns) - col_count} columnas mas)")
                    break

            if col_desc:
                schema_desc.append(f"Tabla: {table_name} ({table_info.get('row_count', 0)} filas)\nColumnas:\n" + "\n".join(col_desc))

        schema_text = "\n\n".join(schema_desc)

        # Also provide list of all tables for reference
        other_tables = [t for t in all_tables if t not in relevant_tables]
        if other_tables:
            schema_text += f"\n\n(Otras tablas disponibles: {', '.join(other_tables[:10])}{'...' if len(other_tables) > 10 else ''})"
        vertical = self.business_context.get("vertical", "unknown") if self.business_context else "unknown"

        prompt = f"""Eres un analista de datos para un negocio tipo "{vertical}" en Mexico.

ESQUEMA DE LA BASE DE DATOS:
{schema_text}

PREGUNTA DEL USUARIO:
{question}

INSTRUCCIONES:
1. Genera UNA consulta SQL simple (DuckDB)
2. Usa nombres de columnas EXACTOS del esquema (con comillas dobles si tienen espacios)
3. Para COUNT usa COUNT(*) - es lo mas seguro
4. Para columnas que parecen texto pero pueden tener numeros, usa TRY_CAST(columna AS DOUBLE) para convertir
5. Para sumar con TRY_CAST: SELECT SUM(TRY_CAST(columna AS DOUBLE)) FROM tabla
6. Limita resultados a 20 filas (usa LIMIT)
7. Mantén el SQL lo más simple posible

Responde SOLO con JSON:
{{
    "sql": "SELECT ...",
    "question_type": "lookup|aggregation|comparison|trend|anomaly"
}}

Si no puedes generar SQL, responde:
{{"sql": null, "question_type": "unknown"}}"""

        # Retry up to 2 times for empty or invalid responses
        max_retries = 2
        for attempt in range(max_retries + 1):
            try:
                logger.info(f"Calling LLM for SQL generation (attempt {attempt + 1}/{max_retries + 1})...")
                result = await llm_client.complete(
                    task="sql_generation",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.2,
                    max_tokens=4096,
                )

                content = result.get("content", "")
                if not content:
                    logger.warning(f"Empty LLM response on attempt {attempt + 1}")
                    if attempt < max_retries:
                        continue
                    return None, "unknown"

                logger.info(f"LLM response: {content[:200]}...")
                if "{" in content:
                    json_str = content[content.find("{"):content.rfind("}")+1]
                    parsed = json.loads(json_str)
                    sql = parsed.get("sql")
                    qtype = parsed.get("question_type", "unknown")
                    logger.info(f"Generated SQL: {sql}, type: {qtype}")
                    return sql, qtype
                else:
                    logger.warning(f"No JSON found in LLM response: {content}")
                    if attempt < max_retries:
                        continue

            except json.JSONDecodeError as e:
                logger.warning(f"JSON parse error on attempt {attempt + 1}: {e}")
                if attempt < max_retries:
                    continue
            except Exception as e:
                logger.exception(f"SQL generation error: {e}")
                break

        return None, "unknown"

    async def _synthesize_response(
        self, question: str, sql: str, result: list, question_type: str
    ) -> str:
        """Synthesize a natural language response from the query results"""

        if not result:
            return "No encontre datos que coincidan con tu pregunta."

        # Format result for LLM
        result_text = json.dumps(result[:10], ensure_ascii=False, indent=2)
        vertical = self.business_context.get("vertical", "negocio") if self.business_context else "negocio"

        prompt = f"""Eres un analista de negocio para un {vertical} mexicano. Responde en espanol amigable.

PREGUNTA: {question}

TIPO DE CONSULTA: {question_type}

RESULTADOS (JSON):
{result_text}

TOTAL DE FILAS: {len(result)}

INSTRUCCIONES:
1. Responde de forma clara y concisa
2. Incluye numeros y datos relevantes
3. Si hay tendencias o patrones, mencionalos
4. Usa formato de moneda mexicana ($X,XXX.XX)
5. Si los datos sugieren algo importante, mencionalo

Genera tu respuesta:"""

        try:
            response = await llm_client.complete(
                task="synthesis",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=500,
            )
            return response["content"]

        except Exception as e:
            logger.error(f"Synthesis error: {e}")
            # Fallback to simple formatting
            if len(result) == 1:
                row = result[0]
                parts = [f"{k}: {v}" for k, v in row.items()]
                return "\n".join(parts)
            else:
                return f"Encontre {len(result)} resultados. Aqui estan los primeros:\n{result_text}"


async def process_query(project_id: str, question: str, conversation_id: str = None) -> dict[str, Any]:
    """Process a query for a project"""
    agent = Agent(project_id)
    return await agent.query(question, conversation_id)
