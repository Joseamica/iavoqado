"""Turso Database Service - Connect to Turso via HTTP API"""

import httpx
import json
from typing import Any, Optional

from app.core.config import settings


class DatabaseService:
    """Service for interacting with Turso database via HTTP API v2"""

    _client: Optional[httpx.Client] = None

    @classmethod
    def reset_client(cls) -> None:
        """Reset the HTTP client to force a fresh connection"""
        if cls._client is not None:
            cls._client.close()
            cls._client = None

    @classmethod
    def get_client(cls) -> httpx.Client:
        """Get or create the HTTP client"""
        if cls._client is None:
            if not settings.turso_database_url or not settings.turso_auth_token:
                raise ValueError("Turso credentials not configured")

            # Convert libsql URL to HTTP URL
            base_url = settings.turso_database_url.replace("libsql://", "https://")
            cls._client = httpx.Client(
                base_url=base_url,
                headers={
                    "Authorization": f"Bearer {settings.turso_auth_token}",
                    "Content-Type": "application/json",
                },
                timeout=30.0,
            )
        return cls._client

    @classmethod
    def execute(cls, sql: str, params: tuple = ()) -> list[dict]:
        """Execute a SQL query and return results as list of dicts"""
        client = cls.get_client()

        # Build Turso HTTP API v2 request format
        # Convert positional params to args array
        args = []
        for p in params:
            if p is None:
                args.append({"type": "null"})
            elif isinstance(p, int):
                args.append({"type": "integer", "value": str(p)})
            elif isinstance(p, float):
                args.append({"type": "float", "value": str(p)})
            else:
                args.append({"type": "text", "value": str(p)})

        stmt = {"sql": sql}
        if args:
            stmt["args"] = args

        payload = {
            "requests": [
                {"type": "execute", "stmt": stmt},
                {"type": "close"},
            ]
        }

        response = client.post("/v2/pipeline", json=payload)
        response.raise_for_status()

        result = response.json()

        # Parse response
        if "results" not in result or len(result["results"]) == 0:
            return []

        first_result = result["results"][0]
        if first_result.get("type") != "ok":
            error = first_result.get("error", {}).get("message", "Unknown error")
            raise Exception(f"Database error: {error}")

        response_data = first_result.get("response", {})
        if response_data.get("type") != "execute":
            return []

        query_result = response_data.get("result", {})
        if "rows" not in query_result:
            return []

        columns = [col["name"] for col in query_result.get("cols", [])]
        rows = []
        for row in query_result.get("rows", []):
            row_dict = {}
            for i, col in enumerate(columns):
                cell = row[i]
                if cell.get("type") == "null":
                    row_dict[col] = None
                elif cell.get("type") == "integer":
                    row_dict[col] = int(cell.get("value", 0))
                elif cell.get("type") == "float":
                    row_dict[col] = float(cell.get("value", 0))
                else:
                    row_dict[col] = cell.get("value")
            rows.append(row_dict)

        return rows

    @classmethod
    def execute_one(cls, sql: str, params: tuple = ()) -> Optional[dict]:
        """Execute a SQL query and return first result"""
        results = cls.execute(sql, params)
        return results[0] if results else None

    @classmethod
    def execute_write(cls, sql: str, params: tuple = ()) -> int:
        """Execute a write query and return rows affected"""
        client = cls.get_client()

        args = []
        for p in params:
            if p is None:
                args.append({"type": "null"})
            elif isinstance(p, int):
                args.append({"type": "integer", "value": str(p)})
            elif isinstance(p, float):
                args.append({"type": "float", "value": str(p)})
            else:
                args.append({"type": "text", "value": str(p)})

        stmt = {"sql": sql}
        if args:
            stmt["args"] = args

        payload = {
            "requests": [
                {"type": "execute", "stmt": stmt},
                {"type": "close"},
            ]
        }

        response = client.post("/v2/pipeline", json=payload)
        response.raise_for_status()

        result = response.json()
        if "results" in result and len(result["results"]) > 0:
            first_result = result["results"][0]
            if first_result.get("type") == "ok":
                response_data = first_result.get("response", {})
                if response_data.get("type") == "execute":
                    return response_data.get("result", {}).get("affected_row_count", 0)
        return 0


# Data Source operations
def get_data_source(data_source_id: str) -> Optional[dict]:
    """Get a data source by ID"""
    return DatabaseService.execute_one(
        "SELECT * FROM data_sources WHERE id = ?",
        (data_source_id,),
    )


def get_data_sources_for_project(project_id: str) -> list[dict]:
    """Get all data sources for a project"""
    return DatabaseService.execute(
        "SELECT * FROM data_sources WHERE project_id = ? ORDER BY created_at DESC",
        (project_id,),
    )


def update_data_source_status(
    data_source_id: str,
    status: str,
    tables_extracted: Optional[list] = None,
    entities_extracted: Optional[list] = None,
    parquet_path: Optional[str] = None,
    has_data_tables: bool = False,
    has_context: bool = False,
) -> None:
    """Update data source processing status"""
    updates = ["status = ?"]
    params: list[Any] = [status]

    if tables_extracted is not None:
        updates.append("tables_extracted = ?")
        params.append(json.dumps(tables_extracted))
        has_data_tables = len(tables_extracted) > 0

    if entities_extracted is not None:
        updates.append("entities_extracted = ?")
        params.append(json.dumps(entities_extracted))

    if parquet_path is not None:
        updates.append("parquet_path = ?")
        params.append(parquet_path)

    updates.append("has_data_tables = ?")
    params.append(1 if has_data_tables else 0)

    updates.append("has_context = ?")
    params.append(1 if has_context else 0)

    params.append(data_source_id)

    sql = f"UPDATE data_sources SET {', '.join(updates)} WHERE id = ?"
    DatabaseService.execute_write(sql, tuple(params))


# Project operations
def get_project(project_id: str) -> Optional[dict]:
    """Get a project by ID"""
    return DatabaseService.execute_one(
        "SELECT * FROM projects WHERE id = ?",
        (project_id,),
    )


def update_project_status(project_id: str, status: str) -> None:
    """Update project status"""
    DatabaseService.execute_write(
        "UPDATE projects SET status = ? WHERE id = ?",
        (status, project_id),
    )


def update_project_schema(
    project_id: str,
    schema_registry: dict,
    business_context: Optional[dict] = None,
    parquet_base_url: Optional[str] = None,
) -> None:
    """Update project schema and context"""
    updates = ["schema_registry = ?"]
    params: list[Any] = [json.dumps(schema_registry)]

    if business_context is not None:
        updates.append("business_context = ?")
        params.append(json.dumps(business_context))

    if parquet_base_url is not None:
        updates.append("parquet_base_url = ?")
        params.append(parquet_base_url)

    params.append(project_id)

    sql = f"UPDATE projects SET {', '.join(updates)} WHERE id = ?"
    DatabaseService.execute_write(sql, tuple(params))
