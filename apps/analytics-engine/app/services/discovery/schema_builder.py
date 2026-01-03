"""Schema Builder - Creates semantic schema from parsed tables"""

import json
import re
from typing import Any, Optional
from app.services.llm.client import llm_client


# Common column name mappings for Mexican businesses
COLUMN_SEMANTICS = {
    # Dates
    "fecha": {"type": "date", "semantic": "date", "description": "Fecha del registro"},
    "date": {"type": "date", "semantic": "date", "description": "Fecha del registro"},
    "created_at": {"type": "datetime", "semantic": "created_at", "description": "Fecha de creacion"},
    "updated_at": {"type": "datetime", "semantic": "updated_at", "description": "Fecha de actualizacion"},

    # Identifiers
    "id": {"type": "id", "semantic": "primary_key", "description": "Identificador unico"},
    "codigo": {"type": "string", "semantic": "code", "description": "Codigo identificador"},
    "sku": {"type": "string", "semantic": "product_code", "description": "Codigo de producto"},

    # Money
    "precio": {"type": "money", "semantic": "price", "description": "Precio"},
    "price": {"type": "money", "semantic": "price", "description": "Precio"},
    "total": {"type": "money", "semantic": "total_amount", "description": "Monto total"},
    "subtotal": {"type": "money", "semantic": "subtotal", "description": "Subtotal"},
    "iva": {"type": "money", "semantic": "tax", "description": "Impuesto IVA"},
    "costo": {"type": "money", "semantic": "cost", "description": "Costo"},
    "cost": {"type": "money", "semantic": "cost", "description": "Costo"},

    # Quantities
    "cantidad": {"type": "integer", "semantic": "quantity", "description": "Cantidad"},
    "qty": {"type": "integer", "semantic": "quantity", "description": "Cantidad"},
    "quantity": {"type": "integer", "semantic": "quantity", "description": "Cantidad"},
    "stock": {"type": "integer", "semantic": "stock_quantity", "description": "Cantidad en inventario"},

    # Names
    "nombre": {"type": "string", "semantic": "name", "description": "Nombre"},
    "name": {"type": "string", "semantic": "name", "description": "Nombre"},
    "producto": {"type": "string", "semantic": "product_name", "description": "Nombre del producto"},
    "product": {"type": "string", "semantic": "product_name", "description": "Nombre del producto"},
    "cliente": {"type": "string", "semantic": "customer_name", "description": "Nombre del cliente"},
    "customer": {"type": "string", "semantic": "customer_name", "description": "Nombre del cliente"},
    "empleado": {"type": "string", "semantic": "employee_name", "description": "Nombre del empleado"},
    "mesero": {"type": "string", "semantic": "waiter_name", "description": "Nombre del mesero"},
    "vendedor": {"type": "string", "semantic": "salesperson_name", "description": "Nombre del vendedor"},

    # Contact
    "email": {"type": "email", "semantic": "email", "description": "Correo electronico"},
    "telefono": {"type": "phone", "semantic": "phone", "description": "Numero de telefono"},
    "phone": {"type": "phone", "semantic": "phone", "description": "Numero de telefono"},
    "direccion": {"type": "string", "semantic": "address", "description": "Direccion"},
    "address": {"type": "string", "semantic": "address", "description": "Direccion"},

    # Status
    "status": {"type": "string", "semantic": "status", "description": "Estado"},
    "estado": {"type": "string", "semantic": "status", "description": "Estado"},
    "activo": {"type": "boolean", "semantic": "is_active", "description": "Esta activo"},

    # Categories
    "categoria": {"type": "string", "semantic": "category", "description": "Categoria"},
    "category": {"type": "string", "semantic": "category", "description": "Categoria"},
    "tipo": {"type": "string", "semantic": "type", "description": "Tipo"},
    "type": {"type": "string", "semantic": "type", "description": "Tipo"},
}


class SchemaBuilder:
    """Builds semantic schema from parsed tables"""

    def __init__(self, vertical: str = "restaurant"):
        self.vertical = vertical

    def build_schema(self, parsed_tables: list[dict[str, Any]]) -> dict[str, Any]:
        """
        Build a semantic schema from parsed tables.

        Returns:
            Schema registry with table definitions and semantic info
        """
        schema = {
            "version": "1.0",
            "vertical": self.vertical,
            "tables": {},
            "relationships": [],
        }

        for table in parsed_tables:
            table_name = self._normalize_table_name(table.get("name", "unknown"))
            columns = table.get("columns", [])
            dtypes = table.get("dtypes", {})

            table_schema = {
                "original_name": table.get("name"),
                "normalized_name": table_name,
                "row_count": table.get("row_count", 0),
                "columns": {},
                "primary_key": None,
                "foreign_keys": [],
            }

            for col in columns:
                col_lower = col.lower()
                col_schema = self._analyze_column(col, dtypes.get(col, "object"))
                table_schema["columns"][col] = col_schema

                # Detect primary key
                if col_schema.get("semantic") == "primary_key":
                    table_schema["primary_key"] = col

            # Try to detect primary key if not found
            if not table_schema["primary_key"]:
                for col in columns:
                    if col.lower() in ("id", f"{table_name}_id", "codigo", "code"):
                        table_schema["primary_key"] = col
                        break

            schema["tables"][table_name] = table_schema

        # Detect relationships between tables
        schema["relationships"] = self._detect_relationships(schema["tables"])

        return schema

    def _normalize_table_name(self, name: str) -> str:
        """Normalize table name for consistency"""
        # Remove file extensions
        name = re.sub(r"\.(xlsx?|csv|pdf)$", "", name, flags=re.IGNORECASE)
        # Convert to lowercase and replace spaces/special chars with underscore
        name = re.sub(r"[^a-zA-Z0-9]", "_", name.lower())
        # Remove multiple underscores
        name = re.sub(r"_+", "_", name)
        # Remove leading/trailing underscores
        name = name.strip("_")
        return name or "table"

    def _analyze_column(self, column_name: str, dtype: str) -> dict[str, Any]:
        """Analyze a column and determine its semantic type"""
        col_lower = column_name.lower()

        # Check for exact matches in our semantic mappings
        if col_lower in COLUMN_SEMANTICS:
            return {
                "original_name": column_name,
                "dtype": dtype,
                **COLUMN_SEMANTICS[col_lower],
            }

        # Check for partial matches
        for key, semantics in COLUMN_SEMANTICS.items():
            if key in col_lower or col_lower in key:
                return {
                    "original_name": column_name,
                    "dtype": dtype,
                    **semantics,
                    "description": f"{semantics['description']} ({column_name})",
                }

        # Infer type from dtype
        inferred_type = self._infer_type_from_dtype(dtype)

        return {
            "original_name": column_name,
            "dtype": dtype,
            "type": inferred_type,
            "semantic": "unknown",
            "description": column_name,
        }

    def _infer_type_from_dtype(self, dtype: str) -> str:
        """Infer semantic type from pandas dtype"""
        dtype_lower = str(dtype).lower()
        if "int" in dtype_lower:
            return "integer"
        elif "float" in dtype_lower:
            return "decimal"
        elif "datetime" in dtype_lower:
            return "datetime"
        elif "date" in dtype_lower:
            return "date"
        elif "bool" in dtype_lower:
            return "boolean"
        else:
            return "string"

    def _detect_relationships(self, tables: dict[str, Any]) -> list[dict[str, Any]]:
        """Detect potential relationships between tables"""
        relationships = []
        table_names = list(tables.keys())

        for table_name, table_schema in tables.items():
            columns = table_schema.get("columns", {})

            for col_name, col_schema in columns.items():
                col_lower = col_name.lower()

                # Check for foreign key patterns
                # Pattern 1: column ends with _id
                if col_lower.endswith("_id"):
                    potential_table = col_lower[:-3]  # Remove _id
                    if potential_table in table_names:
                        relationships.append({
                            "from_table": table_name,
                            "from_column": col_name,
                            "to_table": potential_table,
                            "to_column": "id",
                            "type": "many_to_one",
                            "confidence": 0.9,
                        })

                # Pattern 2: column matches another table name
                elif col_lower in table_names:
                    relationships.append({
                        "from_table": table_name,
                        "from_column": col_name,
                        "to_table": col_lower,
                        "to_column": tables[col_lower].get("primary_key") or "id",
                        "type": "many_to_one",
                        "confidence": 0.7,
                    })

                # Pattern 3: singular form matches a table (empleado -> empleados)
                for other_table in table_names:
                    if other_table != table_name:
                        # Check if column is singular form of table name
                        if (
                            other_table.endswith("s") and
                            col_lower == other_table[:-1]
                        ):
                            relationships.append({
                                "from_table": table_name,
                                "from_column": col_name,
                                "to_table": other_table,
                                "to_column": tables[other_table].get("primary_key") or "id",
                                "type": "many_to_one",
                                "confidence": 0.6,
                            })

        return relationships

    async def enhance_with_llm(
        self, schema: dict[str, Any], sample_data: dict[str, list] = None
    ) -> dict[str, Any]:
        """Use LLM to enhance schema with better descriptions and semantics"""
        try:
            # Prepare schema summary for LLM
            tables_info = []
            for table_name, table_schema in schema.get("tables", {}).items():
                columns = list(table_schema.get("columns", {}).keys())[:15]
                tables_info.append({
                    "table": table_name,
                    "columns": columns,
                    "row_count": table_schema.get("row_count", 0),
                })

            prompt = f"""Analiza este esquema de base de datos de un negocio tipo "{self.vertical}" y mejora las descripciones.

Tablas:
{json.dumps(tables_info, ensure_ascii=False, indent=2)}

Para cada tabla, sugiere:
1. Un nombre mas descriptivo si aplica
2. Una descripcion breve de que contiene
3. Columnas que podrian ser claves foraneas

Responde SOLO con JSON valido:
{{
    "tables": {{
        "nombre_tabla": {{
            "description": "descripcion breve",
            "business_meaning": "significado de negocio",
            "suggested_relationships": ["tabla_relacionada"]
        }}
    }}
}}"""

            result = await llm_client.complete(
                task="discovery",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=8000,
            )

            # Parse and merge LLM enhancements
            content = result["content"]
            if "{" in content:
                json_str = content[content.find("{"):content.rfind("}")+1]
                enhancements = json.loads(json_str)

                for table_name, table_info in enhancements.get("tables", {}).items():
                    if table_name in schema["tables"]:
                        schema["tables"][table_name]["description"] = table_info.get("description")
                        schema["tables"][table_name]["business_meaning"] = table_info.get("business_meaning")

        except Exception as e:
            # Keep original schema on error
            pass

        return schema
