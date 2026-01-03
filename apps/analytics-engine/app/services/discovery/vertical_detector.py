"""Vertical Detector - Detects business vertical from parsed data"""

import json
from typing import Any
from app.services.llm.client import llm_client


# Keywords that strongly indicate a specific vertical
VERTICAL_KEYWORDS = {
    "restaurant": [
        "menu", "platillo", "comida", "bebida", "mesero", "cocina", "receta",
        "ingrediente", "porcion", "orden", "pedido", "propina", "cuenta",
        "comensal", "reservacion", "mesa", "restaurante", "taco", "comedor",
        "desayuno", "almuerzo", "cena", "chef", "cocinero", "bar", "cantina",
    ],
    "retail": [
        "producto", "articulo", "inventario", "stock", "almacen", "bodega",
        "catalogo", "sku", "codigo", "barcode", "proveedor", "compra",
        "tienda", "sucursal", "devolucion", "garantia", "talla", "color",
    ],
    "services": [
        "cita", "servicio", "cliente", "agenda", "horario", "membresia",
        "suscripcion", "sesion", "tratamiento", "consulta", "profesional",
        "salon", "spa", "clinica", "consultorio", "turno", "reserva",
    ],
}


class VerticalDetector:
    """Detects the business vertical (restaurant, retail, services) from parsed data"""

    def detect(self, parsed_tables: list[dict[str, Any]]) -> dict[str, Any]:
        """
        Analyze parsed tables to detect business vertical.

        Returns:
            Dict with vertical name and confidence score
        """
        if not parsed_tables:
            return {"vertical": "unknown", "confidence": 0.0, "signals": []}

        # Collect all column names and sample data
        all_columns = []
        sample_values = []

        for table in parsed_tables:
            columns = table.get("columns", [])
            all_columns.extend([c.lower() for c in columns])

            # Get sample values if available
            if "sample_data" in table:
                for row in table["sample_data"][:5]:
                    for val in row.values():
                        if isinstance(val, str):
                            sample_values.append(val.lower())

        # Count keyword matches for each vertical
        scores = {}
        signals = {}

        for vertical, keywords in VERTICAL_KEYWORDS.items():
            matches = []
            for keyword in keywords:
                # Check columns
                for col in all_columns:
                    if keyword in col:
                        matches.append(f"column:{col}")
                # Check sample values
                for val in sample_values:
                    if keyword in val:
                        matches.append(f"value:{val[:30]}")

            scores[vertical] = len(set(matches))  # Unique matches
            signals[vertical] = list(set(matches))[:10]  # Top 10 signals

        # Determine winner
        if not any(scores.values()):
            return {"vertical": "unknown", "confidence": 0.0, "signals": []}

        max_score = max(scores.values())
        total_score = sum(scores.values())

        winner = max(scores, key=scores.get)
        confidence = (max_score / total_score) if total_score > 0 else 0.0

        return {
            "vertical": winner,
            "confidence": round(confidence, 2),
            "signals": signals[winner],
            "all_scores": scores,
        }

    async def detect_with_llm(
        self, parsed_tables: list[dict[str, Any]], text_chunks: list[str] = None
    ) -> dict[str, Any]:
        """
        Use LLM to detect business vertical with higher accuracy.
        Falls back to keyword detection if LLM fails.
        """
        # First try keyword-based detection
        keyword_result = self.detect(parsed_tables)

        # If confidence is high enough, use keyword result
        if keyword_result["confidence"] >= 0.7:
            return keyword_result

        # Otherwise, use LLM for better detection
        try:
            # Prepare context for LLM
            tables_summary = []
            for table in parsed_tables[:5]:  # Limit to 5 tables
                tables_summary.append({
                    "name": table.get("name", "unknown"),
                    "columns": table.get("columns", [])[:15],  # Limit columns
                    "row_count": table.get("row_count", 0),
                })

            prompt = f"""Analiza estas tablas de datos de un negocio mexicano y determina el tipo de negocio.

Tablas encontradas:
{json.dumps(tables_summary, ensure_ascii=False, indent=2)}

{"Fragmentos de documentos:" + chr(10) + chr(10).join(text_chunks[:3]) if text_chunks else ""}

Responde SOLO con un JSON válido:
{{
    "vertical": "restaurant" | "retail" | "services" | "unknown",
    "confidence": 0.0 a 1.0,
    "reasoning": "explicación breve"
}}"""

            result = await llm_client.complete(
                task="discovery",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=4000,
            )

            # Parse LLM response
            content = result["content"]
            # Try to extract JSON from response
            if "{" in content:
                json_str = content[content.find("{"):content.rfind("}")+1]
                llm_result = json.loads(json_str)

                return {
                    "vertical": llm_result.get("vertical", keyword_result["vertical"]),
                    "confidence": llm_result.get("confidence", keyword_result["confidence"]),
                    "signals": keyword_result.get("signals", []),
                    "reasoning": llm_result.get("reasoning", ""),
                    "method": "llm",
                }

        except Exception as e:
            # Fall back to keyword result
            pass

        return {**keyword_result, "method": "keywords"}
