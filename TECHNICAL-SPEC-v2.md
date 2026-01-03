# IAvoqado Technical Specification v2.0

> **Para Claude Code CLI**: Este documento contiene todo lo necesario para construir IAvoqado. IAvoqado NO es un simple "BI con Text-to-SQL". Es un **AI Business Agent** que razona sobre datos Y conocimiento para responder preguntas complejas.

---

## 1. Quick Context

### Qué es IAvoqado

**AI Business Agent para comercios mexicanos.**

Un analista de negocio virtual que entiende TODO sobre una empresa (datos operativos + documentos + conocimiento) y responde preguntas complejas mediante razonamiento multi-paso.

### Ejemplo de lo que DEBE responder

```
Usuario: "Ana mi mejor clienta dejó de venir, ¿por qué?"

IAvoqado:
"Ana García es tu mejor clienta - $47,200 desde 2021, venía cada 4 días.
 Su última visita fue hace 43 días. Encontré:
 
 📊 El 15 de noviembre subiste precios 15%
 👤 Roberto, su mesero habitual, renunció el 20 de noviembre  
 📍 Abriste sucursal en Polanco el 1 de dic - Ana vive en Polanco
 
 ¿Quieres que te prepare un mensaje para contactarla?"
```

Esto requiere: identificar entidad → validar afirmación → detectar anomalía → correlacionar eventos → sintetizar respuesta. **No es un simple Text-to-SQL.**

### Dos Tipos de Contenido

| Tipo | Qué es | Dónde se guarda | Para qué |
|------|--------|-----------------|----------|
| **Datos** | Tablas numéricas (ventas, inventario) | DuckDB | Queries SQL |
| **Conocimiento** | Documentos, contratos, políticas, recetas | Vector DB | RAG / Búsqueda semántica |

Muchos archivos generan AMBOS (ej: menú tiene precios Y descripciones).

### Taxonomía de Preguntas

| Nivel | Ejemplo | Qué requiere |
|-------|---------|--------------|
| 1. Lookup | "¿Cuánto vendí ayer?" | 1 query SQL |
| 2. Agregación | "Top 5 productos" | 1 query con GROUP BY |
| 3. Comparación | "Ventas vs mes pasado" | 2+ queries + cálculo |
| 4. Tendencia | "¿Ventas subiendo?" | Análisis estadístico |
| 5. Anomalía | "¿Algo raro esta semana?" | Detección de outliers |
| 6. Causalidad | "¿Por qué bajaron ventas?" | Multi-step + correlación |
| 7. Entidad | "¿Por qué Ana no vuelve?" | Identificar + analizar |
| 8. Predicción | "¿Cuánto venderé?" | Proyección |
| 9. Recomendación | "¿Subo precios?" | Análisis + sugerencia |
| 10. Conocimiento | "¿Qué dice mi contrato?" | RAG puro |
| 11. Híbrido | "¿Cuánto cuesta hacer tacos?" | RAG (receta) + SQL (precios) |

### Fuentes de Datos

| Fase | Tipo | Ejemplos | Conexión |
|------|------|----------|----------|
| **1** | Archivos | Excel, CSV, PDF, Word, imágenes, TXT | Upload directo |
| **2A** | BD Nube | MySQL, PostgreSQL en AWS/Railway | URL conexión |
| **2B** | BD Local | SoftRestaurant, Aspel, ContPAQ | Agent instalado |
| **3** | APIs | Shopify, WooCommerce | OAuth |

### Diferenciador: Discovery-First + Agent

En lugar de Text-to-SQL directo:

1. **Business Discovery**: Analizamos TODOS los archivos para entender el negocio
2. **Entity Extraction**: Extraemos entidades de contratos, manuales, recetas
3. **Knowledge Indexing**: Documentos van a Vector DB para RAG
4. **Schema Registry**: Metadata semántico de tablas + relaciones
5. **AI Agent**: Razona y planea antes de ejecutar queries

**Resultado**: Puede responder "¿Por qué Ana no vuelve?" no solo "¿Cuánto vendí?"

### Verticales Soportadas

| Vertical | Sub-segmentos |
|----------|---------------|
| **Alimentos & Bebidas** | Restaurantes, cafeterías, bares, taquerías, fondas |
| **Retail** | Tiendas de ropa, zapaterías, abarrotes, ferreterías |
| **Belleza & Bienestar** | Salones, spas, barberías, gimnasios |
| **Servicios** | Consultorios, despachos, talleres, veterinarias |

### Escalas de Cliente

| Segmento | Descripción | Datos Típicos |
|----------|-------------|---------------|
| **Micro** | 1 local, dueño = operador | 2-10 archivos Excel/mes |
| **Pequeño** | 1-3 locales, sin IT | 10-50 archivos |
| **Mediano** | 4-20 locales, quizá 1 persona de sistemas | 100s de archivos |
| **Cadena** | 20-100+ locales, equipo IT | Miles de archivos, DBs, APIs |

---

## 2. Tech Stack

### 2.1 Monorepo Structure

```
iavoqado/
├── apps/
│   ├── api-gateway/          # Bun + Hono (TypeScript)
│   ├── analytics-engine/     # Python + FastAPI
│   └── web/                  # Next.js 15 + React 19
├── packages/
│   ├── shared-types/         # TypeScript types compartidos
│   ├── database/             # Drizzle ORM + schemas
│   └── llm-client/           # Cliente unificado para LLMs
├── config/
│   ├── models.yaml           # Configuración de modelos LLM
│   └── verticals/            # Conocimiento por vertical
├── docker/
│   └── docker-compose.yml
├── turbo.json
└── package.json
```

### 2.2 Tecnologías Exactas

| Componente | Tecnología | Versión | Justificación |
|------------|------------|---------|---------------|
| **Monorepo** | Turborepo | latest | Build caching, task orchestration |
| **API Gateway** | Bun + Hono | Bun 1.1+, Hono 4+ | Ultra-fast, TypeScript nativo |
| **Analytics Engine** | Python + FastAPI | Python 3.12, FastAPI 0.115+ | Ecosistema pandas/duckdb |
| **Web Frontend** | Next.js + React | Next 15, React 19 | App Router, Server Components |
| **Styling** | Tailwind CSS | 3.4+ | Utility-first |
| **UI Components** | shadcn/ui | latest | Componentes accesibles |
| **Database (metadata)** | Turso (libSQL) | latest | SQLite distribuido, edge-ready |
| **Database (analytics)** | DuckDB / ClickHouse | DuckDB 1.1+ | Escala según tier |
| **ORM** | Drizzle | latest | Type-safe, lightweight |
| **Storage** | Cloudflare R2 | - | S3-compatible, económico |
| **Auth** | Better Auth | latest | Simple, extensible |
| **Validation** | Zod | 3.23+ | Runtime validation |
| **LLM Client** | Vercel AI SDK | 4+ | Multi-provider, streaming |

### 2.3 LLM Models (Diciembre 2025)

Configuración en `config/models.yaml` - ver sección "Model Abstraction Layer".

| Tier | Modelo Default | Precio (per 1M tokens) | Uso |
|------|----------------|------------------------|-----|
| **Tier 1** | `gpt-5-mini` | $0.25 in / $2.00 out | 80% queries simples |
| **Tier 2** | `gemini-3-flash` | $0.50 in / $3.00 out | 15% queries complejos |
| **Tier 3** | `claude-sonnet-4-5-20250514` | $3.00 in / $15.00 out | 5% Python fallback |
| **Discovery** | `gpt-5-mini` | $0.25 in / $2.00 out | Schema inference |
| **Agent** | `claude-sonnet-4-5-20250514` | $3.00 in / $15.00 out | Razonamiento multi-paso |

---

## 2.5 AI Agent Architecture

### El Core: Agent que Razona

IAvoqado NO es Text-to-SQL directo. Es un **Agente** que:

1. **Entiende** la pregunta (query understanding)
2. **Planea** los pasos necesarios (planning)
3. **Ejecuta** herramientas (tool execution)
4. **Razona** sobre resultados (reasoning)
5. **Sintetiza** respuesta (synthesis)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         AI AGENT ARCHITECTURE                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   Usuario: "Ana mi mejor clienta dejó de venir, ¿por qué?"                  │
│                                    │                                         │
│                                    ▼                                         │
│   ┌────────────────────────────────────────────────────────────────────┐    │
│   │                         AGENT CORE                                  │    │
│   ├────────────────────────────────────────────────────────────────────┤    │
│   │                                                                     │    │
│   │   1. QUERY UNDERSTANDING                                            │    │
│   │      ───────────────────                                            │    │
│   │      Input: "Ana mi mejor clienta dejó de venir, ¿por qué?"        │    │
│   │      Extrae:                                                        │    │
│   │      • Entidad: "Ana" (cliente)                                     │    │
│   │      • Afirmación a validar: "mejor clienta"                        │    │
│   │      • Patrón a detectar: "dejó de venir"                          │    │
│   │      • Objetivo: inferir causa                                      │    │
│   │      • Tipo: ANÁLISIS COMPLEJO (nivel 7)                           │    │
│   │                                                                     │    │
│   │   2. PLANNING                                                       │    │
│   │      ────────                                                       │    │
│   │      Genera plan:                                                   │    │
│   │      Step 1: Identificar a Ana en BD                               │    │
│   │      Step 2: Verificar si es mejor clienta                         │    │
│   │      Step 3: Analizar patrón de visitas                            │    │
│   │      Step 4: Buscar eventos correlacionados                        │    │
│   │      Step 5: Sintetizar hipótesis                                  │    │
│   │                                                                     │    │
│   │   3. EXECUTION                                                      │    │
│   │      ─────────                                                      │    │
│   │      Ejecuta cada paso usando herramientas...                      │    │
│   │                                                                     │    │
│   └───────────────────────────────┬────────────────────────────────────┘    │
│                                   │                                          │
│                                   │ Usa herramientas                         │
│                                   ▼                                          │
│   ┌────────────────────────────────────────────────────────────────────┐    │
│   │                           TOOLS                                     │    │
│   ├────────────────────────────────────────────────────────────────────┤    │
│   │                                                                     │    │
│   │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐    │    │
│   │  │    SQL Tool     │  │ Knowledge Tool  │  │   Stats Tool    │    │    │
│   │  │                 │  │                 │  │                 │    │    │
│   │  │ • SELECT/JOIN   │  │ • Buscar docs   │  │ • Trends        │    │    │
│   │  │ • Aggregate     │  │ • Contratos     │  │ • Anomalies     │    │    │
│   │  │ • Compare       │  │ • Políticas     │  │ • Correlations  │    │    │
│   │  │                 │  │ • Recetas       │  │ • Forecasts     │    │    │
│   │  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘    │    │
│   │           │                    │                    │              │    │
│   │           ▼                    ▼                    ▼              │    │
│   │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐    │    │
│   │  │     DuckDB      │  │   Vector DB     │  │    Business     │    │    │
│   │  │    (Datos)      │  │ (Conocimiento)  │  │    Context      │    │    │
│   │  └─────────────────┘  └─────────────────┘  └─────────────────┘    │    │
│   │                                                                     │    │
│   └────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
│   4. REASONING                                                              │
│      ─────────                                                              │
│      Analiza resultados de cada step:                                       │
│      • Ana es cliente #1 (confirmado)                                       │
│      • Última visita hace 43 días (anomalía detectada)                     │
│      • Eventos cercanos: subida precios, renuncia Roberto, nueva sucursal  │
│      • Roberto la atendía 80% de veces                                     │
│      • Ana vive en Polanco (donde nueva sucursal)                          │
│                                                                              │
│   5. SYNTHESIS                                                              │
│      ─────────                                                              │
│      Genera respuesta coherente con hallazgos priorizados                  │
│      y sugerencia de acción                                                 │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Herramientas del Agent

```python
# analytics-engine/app/services/tools/

class SQLTool:
    """Ejecuta queries SQL en DuckDB."""
    
    async def execute(self, query: str) -> SQLResult:
        # Valida query (no permite DROP, DELETE, etc.)
        # Ejecuta en DuckDB
        # Retorna resultados estructurados
        pass

class KnowledgeTool:
    """Busca en documentos indexados (RAG)."""
    
    async def search(self, query: str, top_k: int = 5) -> List[Document]:
        # Genera embedding del query
        # Busca en Vector DB
        # Retorna chunks relevantes con metadata
        pass

class StatsTool:
    """Análisis estadístico y detección de patrones."""
    
    async def detect_anomaly(self, data: DataFrame, column: str) -> AnomalyResult:
        # Detecta valores fuera de lo normal
        pass
    
    async def find_trend(self, data: DataFrame, date_col: str, value_col: str) -> TrendResult:
        # Analiza tendencia (subiendo/bajando/estable)
        pass
    
    async def correlate_events(self, target_date: date, window_days: int) -> List[Event]:
        # Busca eventos cercanos a una fecha
        pass
```

### Flujo de Ejecución del Agent

```python
# analytics-engine/app/services/agent/core.py

class IAvoqadoAgent:
    """AI Business Agent principal."""
    
    def __init__(self, project: Project):
        self.project = project
        self.sql_tool = SQLTool(project.duckdb_path)
        self.knowledge_tool = KnowledgeTool(project.vector_store)
        self.stats_tool = StatsTool()
        self.llm = get_llm_client("agent")
    
    async def answer(self, question: str) -> AgentResponse:
        # 1. Query Understanding
        understanding = await self._understand_query(question)
        
        # 2. Planning
        plan = await self._create_plan(understanding)
        
        # 3. Execution
        results = []
        for step in plan.steps:
            result = await self._execute_step(step)
            results.append(result)
            
            # El agent puede ajustar el plan basado en resultados
            if result.suggests_new_step:
                plan = await self._adjust_plan(plan, result)
        
        # 4. Reasoning
        analysis = await self._reason_over_results(results)
        
        # 5. Synthesis
        response = await self._synthesize_response(analysis, understanding)
        
        return response
    
    async def _execute_step(self, step: PlanStep) -> StepResult:
        """Ejecuta un paso del plan usando la herramienta apropiada."""
        
        if step.tool == "sql":
            return await self.sql_tool.execute(step.params["query"])
        
        elif step.tool == "knowledge":
            return await self.knowledge_tool.search(step.params["query"])
        
        elif step.tool == "stats":
            method = getattr(self.stats_tool, step.params["method"])
            return await method(**step.params["args"])
        
        else:
            raise ValueError(f"Unknown tool: {step.tool}")
```

---

## 3. Arquitectura Multi-Escala

### 3.1 Tres Tiers de Infraestructura

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         ARQUITECTURA MULTI-ESCALA                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │  TIER: EDGE (Micro/Pequeño)                                          │    │
│  │  Datos: < 100MB, < 500K filas                                        │    │
│  │  Engine: DuckDB embebido (WASM en browser o server-side)            │    │
│  │  Storage: Parquet en R2                                              │    │
│  │  Costo infra: ~$0/usuario (serverless)                              │    │
│  │  Latencia: <500ms                                                    │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                              │                                               │
│                              ▼                                               │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │  TIER: STANDARD (Mediano)                                            │    │
│  │  Datos: 100MB - 10GB, 500K - 50M filas                              │    │
│  │  Engine: DuckDB en servidor dedicado (Fly.io/Railway)               │    │
│  │  Storage: Parquet en R2 + DuckDB persistent                         │    │
│  │  Costo infra: ~$20-50/usuario/mes                                   │    │
│  │  Latencia: <2s                                                       │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                              │                                               │
│                              ▼                                               │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │  TIER: ENTERPRISE (Cadena)                                           │    │
│  │  Datos: 10GB+, 50M+ filas                                           │    │
│  │  Engine: ClickHouse Cloud o Motherduck                              │    │
│  │  Storage: Data lake (Delta/Iceberg) en R2                           │    │
│  │  Costo infra: $100-500/usuario/mes                                  │    │
│  │  Latencia: <5s para queries complejos                               │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Auto-Scaling Logic

```typescript
// services/tier-manager.ts

type InfraTier = 'edge' | 'standard' | 'enterprise';

interface ProjectStats {
  totalRows: number;
  totalSizeMb: number;
  tableCount: number;
  avgQueryLatencyMs: number;
}

function determineTier(stats: ProjectStats): InfraTier {
  const { totalRows, totalSizeMb } = stats;
  
  if (totalRows < 500_000 && totalSizeMb < 100) {
    return 'edge';  // DuckDB WASM/embedded
  }
  
  if (totalRows < 50_000_000 && totalSizeMb < 10_000) {
    return 'standard';  // DuckDB server
  }
  
  return 'enterprise';  // ClickHouse/Motherduck
}

// Se re-evalúa cada vez que se sube un archivo
// Si cruza el threshold, migración automática al siguiente tier
```

### 3.3 Migración Transparente

Cuando un proyecto cruza el threshold:

1. **Detectar** que proyecto necesita upgrade
2. **Notificar** al usuario ("Tu negocio está creciendo 📈")
3. **Migrar en background** (exportar → crear nuevo engine → importar)
4. **Switch** connection string
5. **Confirmar** al usuario

**Downtime: 0** - queries siguen ejecutándose en tier anterior hasta completar migración.

---

## 3.5 Data Sources: Estrategia por Fases

### Visión General

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DATA SOURCES - ROADMAP                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   FASE 1: ARCHIVOS (MVP)                                                    │
│   ══════════════════════                                                    │
│   • Excel, CSV, PDF                                                         │
│   • Upload → Discovery → DuckDB nuestro → Query                            │
│   • Target: Micros y pequeños negocios                                      │
│   • Timeline: Semanas 1-8                                                   │
│                                                                              │
│   ─────────────────────────────────────────────────────────────────────     │
│                                                                              │
│   FASE 2: BASES DE DATOS                                                    │
│   ══════════════════════                                                    │
│                                                                              │
│   FASE 2A: BD en la Nube (conexión directa)                                │
│   ─────────────────────────────────────────                                 │
│   • MySQL, PostgreSQL, SQL Server en AWS/GCP/Azure/Railway/PlanetScale     │
│   • Solo necesitamos: URL de conexión                                       │
│   • Introspección → Schema Registry → Query DIRECTO a su BD                │
│   • NO copiamos datos                                                       │
│   • Timeline: Semanas 9-12                                                  │
│                                                                              │
│   FASE 2B: BD Locales (requiere Agent)                                     │
│   ────────────────────────────────────                                      │
│   • SoftRestaurant (Firebird), Aspel, ContPAQ, BD locales                  │
│   • Requiere: IAvoqado Agent instalado en su computadora                   │
│   • Agent conecta via WebSocket (outbound, sin puertos)                    │
│   • Estrategia híbrida: Sync + Query directo                               │
│   • Timeline: Semanas 13-20                                                 │
│                                                                              │
│   ─────────────────────────────────────────────────────────────────────     │
│                                                                              │
│   FASE 3: INTEGRACIONES (APIs)                                              │
│   ════════════════════════════                                              │
│   • Shopify, WooCommerce, Toast, etc.                                       │
│   • OAuth → Sync via API → DuckDB nuestro                                  │
│   • Timeline: Post-lanzamiento                                              │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## FASE 1: Archivos (MVP)

### 1.1 Tipos de Archivos Soportados

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    ARCHIVOS SOPORTADOS                                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   Hay DOS categorías de output:                                             │
│                                                                              │
│   DATA TABLES (→ DuckDB → SQL Queries)                                      │
│   ─────────────────────────────────────                                     │
│   Datos estructurados para queries: "¿Cuánto vendí?"                        │
│                                                                              │
│   CONTEXT STORE (→ Vector DB → RAG)                                         │
│   ──────────────────────────────────                                        │
│   Documentos para enriquecer respuestas: "Según tu política..."            │
│                                                                              │
│   ─────────────────────────────────────────────────────────────────────     │
│                                                                              │
│   TIPO        │ EXTENSIONES      │ OUTPUT           │ LIBRERÍA              │
│   ────────────┼──────────────────┼──────────────────┼───────────────────    │
│   Excel       │ .xlsx, .xls      │ Data Tables      │ openpyxl, pandas     │
│   CSV         │ .csv, .tsv       │ Data Tables      │ pandas               │
│   PDF         │ .pdf             │ Tablas + Context │ tabula-py, pdfplumber│
│   Imagen      │ .jpg, .png, etc  │ Tablas o Context │ pytesseract, img2table│
│   Word        │ .docx, .doc      │ Tablas + Context │ python-docx          │
│   TXT         │ .txt             │ Depende          │ pandas               │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 1.2 Pipeline de Procesamiento

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         FILE PROCESSING PIPELINE                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   Usuario sube archivo(s)                                                    │
│          │                                                                   │
│          ▼                                                                   │
│   ┌─────────────────┐                                                       │
│   │ Detectar tipo   │  mime type + extensión                                │
│   │ + Validar       │  tamaño < 50MB, formato válido                        │
│   └────────┬────────┘                                                       │
│            │                                                                 │
│   ┌────────┴────────────────────────────────────────────────────────┐       │
│   │                                                                  │       │
│   ▼                    ▼                    ▼                    ▼          │
│ EXCEL/CSV           PDF                  IMAGEN               WORD          │
│    │                  │                    │                    │           │
│    ▼                  ▼                    ▼                    ▼           │
│ ┌────────┐      ┌──────────┐        ┌──────────┐        ┌──────────┐       │
│ │ pandas │      │ tabula + │        │   OCR    │        │ python-  │       │
│ │ parse  │      │pdfplumber│        │pytesseract│       │  docx    │       │
│ └───┬────┘      └────┬─────┘        └────┬─────┘        └────┬─────┘       │
│     │                │                   │                   │              │
│     │           ┌────┴────┐         ┌────┴────┐         ┌────┴────┐        │
│     │           │         │         │         │         │         │        │
│     │         Tablas   Texto    Ticket/   Otro       Tablas   Texto       │
│     │           │         │     Factura     │           │         │        │
│     │           │         │         │       │           │         │        │
│     ▼           ▼         ▼         ▼       ▼           ▼         ▼        │
│ ┌─────────────────────┐  ┌─────────────────────────────────────────────┐   │
│ │                     │  │                                             │   │
│ │    DATA TABLES      │  │              CONTEXT STORE                  │   │
│ │    ────────────     │  │              ─────────────                  │   │
│ │                     │  │                                             │   │
│ │  • DuckDB           │  │  • Vector embeddings                        │   │
│ │  • Schema Registry  │  │  • Turso Vector o pgvector                 │   │
│ │  • SQL Queries      │  │  • RAG retrieval                            │   │
│ │                     │  │                                             │   │
│ └─────────────────────┘  └─────────────────────────────────────────────┘   │
│            │                              │                                 │
│            └──────────────┬───────────────┘                                 │
│                           │                                                 │
│                           ▼                                                 │
│              ┌─────────────────────────┐                                   │
│              │      QUERY ENGINE       │                                   │
│              │      ────────────       │                                   │
│              │                         │                                   │
│              │  ¿Pregunta de datos?    │                                   │
│              │  → SQL a DuckDB         │                                   │
│              │                         │                                   │
│              │  ¿Pregunta de contexto? │                                   │
│              │  → RAG a Vector Store   │                                   │
│              │                         │                                   │
│              │  ¿Híbrida?              │                                   │
│              │  → SQL + RAG            │                                   │
│              │                         │                                   │
│              └─────────────────────────┘                                   │
│                                                                              │
│   Storage:                                                                   │
│   • Archivos originales → Cloudflare R2                                     │
│   • Data Tables → DuckDB (Parquet en R2)                                   │
│   • Context → Vector embeddings en Turso Vector                            │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 1.3 Ejemplos por Vertical

```
RESTAURANTE:
────────────
• ventas_diciembre.xlsx     → Tabla "ventas" (Data Table)
• estado_cuenta_banco.pdf   → Tabla "movimientos" (extrae tablas)
• ticket_proveedor.jpg      → Tabla "compras" (OCR → estructura)
• recetas.docx              → Contexto (para "¿cuánto cuesta hacer tacos?")
• menu.jpg                  → Contexto visual (descripción de platillos)

RETAIL:
───────
• inventario.xlsx           → Tabla "inventario"
• ventas_pos.csv            → Tabla "ventas"
• catalogo_proveedor.pdf    → Tablas de precios + Contexto
• fotos_productos/          → Contexto visual

CONSULTORIO:
────────────
• citas.xlsx                → Tabla "citas"
• facturas.pdf              → Tabla "facturacion"
• protocolos.docx           → Contexto
```

### 1.4 Sub-fases de Implementación

```
FASE 1A: Core (Semanas 1-6)
═══════════════════════════
✅ Excel (.xlsx, .xls)
✅ CSV (.csv, .tsv)
→ Valida el core: Discovery + Text-to-SQL + Chat

FASE 1B: PDF + Imágenes (Semanas 7-8)
═════════════════════════════════════
✅ PDF con tablas (tabula-py)
✅ PDF texto (pdfplumber) → Context
✅ Imágenes de tickets (OCR básico)
→ Extiende a fuentes comunes

FASE 1C: Contexto (Semanas 9-10)
════════════════════════════════
✅ Word (tablas + texto)
✅ Imágenes como contexto
✅ Vector Store completo
✅ RAG funcionando
→ Respuestas enriquecidas
```

### 1.5 Lo que se construye en Fase 1

| Componente | Descripción | Sub-fase |
|------------|-------------|----------|
| Upload API | Recibir archivos, detectar tipo, guardar en R2 | 1A |
| Excel Parser | .xlsx, .xls → DataFrame | 1A |
| CSV Parser | .csv, .tsv → DataFrame | 1A |
| Discovery Engine | Analizar estructura, inferir schema | 1A |
| Vertical Detection | Detectar tipo de negocio | 1A |
| Onboarding Questions | Preguntas contextuales | 1A |
| Schema Registry | Metadata unificado | 1A |
| DuckDB Builder | Crear BD optimizada | 1A |
| Text-to-SQL | Generar queries | 1A |
| Query Executor | Ejecutar en DuckDB | 1A |
| Chat UI | Interfaz de preguntas | 1A |
| PDF Parser | Tablas + Texto de PDFs | 1B |
| Image Parser | OCR para tickets/facturas | 1B |
| Word Parser | Tablas + Texto de .docx | 1C |
| Context Store | Vector embeddings | 1C |
| RAG Engine | Retrieval para contexto | 1C |
| Query Classifier | ¿Datos o Contexto o Híbrido? | 1C |

---

## FASE 2A: Bases de Datos en la Nube

### 2A.1 Concepto

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    FASE 2A: BD EN LA NUBE                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   Requisito del usuario: Solo proporcionar URL de conexión                  │
│   ─────────────────────────────────────────────────────────                 │
│                                                                              │
│   mysql://user:pass@db.railway.app:3306/restaurante                        │
│   postgresql://user:pass@db.supabase.co:5432/mydb                          │
│   sqlserver://user:pass@myserver.database.windows.net:1433/db              │
│                                                                              │
│   ─────────────────────────────────────────────────────────────────────     │
│                                                                              │
│   Flujo:                                                                     │
│                                                                              │
│   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐                  │
│   │  Usuario    │     │  IAvoqado   │     │   BD del    │                  │
│   │  ingresa    │────▶│   Cloud     │────▶│   cliente   │                  │
│   │  URL        │     │             │     │  (Railway)  │                  │
│   └─────────────┘     └─────────────┘     └─────────────┘                  │
│                              │                   │                          │
│                              │   1. Test conn    │                          │
│                              │──────────────────▶│                          │
│                              │                   │                          │
│                              │   2. Introspect   │                          │
│                              │──────────────────▶│                          │
│                              │   (schema, FKs,   │                          │
│                              │    triggers, SPs) │                          │
│                              │◀──────────────────│                          │
│                              │                   │                          │
│                              │   3. Sample data  │                          │
│                              │──────────────────▶│                          │
│                              │   (estadísticas,  │                          │
│                              │    no datos raw)  │                          │
│                              │◀──────────────────│                          │
│                              │                   │                          │
│                       ┌──────┴──────┐            │                          │
│                       │   Schema    │            │                          │
│                       │  Registry   │            │                          │
│                       └──────┬──────┘            │                          │
│                              │                   │                          │
│                              │   4. User query   │                          │
│                              │   "¿Ventas hoy?"  │                          │
│                              │                   │                          │
│                              │   5. Text-to-SQL  │                          │
│                              │   genera query    │                          │
│                              │                   │                          │
│                              │   6. Query        │                          │
│                              │──────────────────▶│                          │
│                              │◀──────────────────│                          │
│                              │   7. Resultado    │                          │
│                              │                   │                          │
│                                                                              │
│   ✅ NO copiamos datos - query directo a su BD                              │
│   ✅ Siempre datos frescos (real-time)                                      │
│   ✅ Sin agente, sin instalación                                            │
│   ✅ Funciona si su BD está accesible desde internet                        │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2A.2 Bases de Datos Soportadas (Fase 2A)

| Driver | Connection String Example | Librería Python |
|--------|---------------------------|-----------------|
| **MySQL** | `mysql://user:pass@host:3306/db` | `aiomysql` |
| **PostgreSQL** | `postgresql://user:pass@host:5432/db` | `asyncpg` |
| **SQL Server** | `mssql://user:pass@host:1433/db` | `aioodbc` |
| **MariaDB** | `mariadb://user:pass@host:3306/db` | `aiomysql` |

### 2A.3 Introspección para BD en la Nube

```python
# analytics-engine/app/services/connectors/cloud_db.py

from typing import Literal
from urllib.parse import urlparse

class CloudDatabaseConnector:
    """Conector para bases de datos accesibles desde internet."""
    
    SUPPORTED_DRIVERS = ['mysql', 'postgresql', 'mssql', 'mariadb']
    
    def __init__(self, connection_url: str):
        parsed = urlparse(connection_url)
        self.driver = parsed.scheme.replace('mysql', 'mysql').replace('postgres', 'postgresql')
        self.host = parsed.hostname
        self.port = parsed.port
        self.database = parsed.path.lstrip('/')
        self.username = parsed.username
        self.password = parsed.password
    
    async def test_connection(self) -> ConnectionTestResult:
        """Probar que podemos conectarnos."""
        try:
            conn = await self._connect()
            await conn.execute("SELECT 1")
            server_version = await self._get_server_version(conn)
            await conn.close()
            return ConnectionTestResult(
                success=True,
                latency_ms=elapsed,
                server_version=server_version
            )
        except Exception as e:
            return ConnectionTestResult(success=False, error=str(e))
    
    async def introspect(self) -> IntrospectionResult:
        """Introspección completa del schema."""
        conn = await self._connect()
        
        result = IntrospectionResult()
        
        # 1. Obtener tablas
        result.tables = await self._get_tables(conn)
        
        # 2. Obtener columnas de cada tabla
        result.columns = await self._get_columns(conn)
        
        # 3. Obtener foreign keys
        result.foreign_keys = await self._get_foreign_keys(conn)
        
        # 4. Obtener triggers
        result.triggers = await self._get_triggers(conn)
        
        # 5. Obtener stored procedures
        result.stored_procedures = await self._get_stored_procedures(conn)
        
        # 6. Sample de datos para análisis semántico
        result.samples = await self._sample_tables(conn, result.tables)
        
        await conn.close()
        return result
    
    async def execute_query(self, sql: str, timeout: int = 30) -> QueryResult:
        """Ejecutar query directamente en la BD del cliente."""
        conn = await self._connect()
        try:
            # Timeout para evitar queries muy largos
            result = await asyncio.wait_for(
                conn.fetch(sql),
                timeout=timeout
            )
            return QueryResult(
                success=True,
                columns=[col.name for col in result.columns],
                rows=result.rows,
                row_count=len(result.rows)
            )
        finally:
            await conn.close()
```

### 2A.4 Lo que se construye en Fase 2A

| Componente | Descripción | Depende de |
|------------|-------------|------------|
| Connection Manager | Guardar/gestionar conexiones | Fase 1 completa |
| Cloud DB Connector | Conectar a MySQL/PostgreSQL/etc | Connection Manager |
| DB Introspector | Obtener schema, FKs, triggers | Cloud DB Connector |
| Remote Query Executor | Ejecutar queries en BD remota | DB Introspector |
| UI: Add Connection | Formulario para agregar BD | Chat UI (Fase 1) |

---

## FASE 2B: Bases de Datos Locales (Agent)

### 2B.1 El Problema

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    EL PROBLEMA CON BD LOCALES                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   SoftRestaurant, Aspel, ContPAQ, etc. típicamente corren LOCALMENTE:       │
│                                                                              │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                                                                      │   │
│   │   🏪 Restaurante "El Güero"                                         │   │
│   │                                                                      │   │
│   │   ┌──────────────────────┐                                          │   │
│   │   │  Computadora del POS │                                          │   │
│   │   │  ┌────────────────┐  │                                          │   │
│   │   │  │ SoftRestaurant │  │                                          │   │
│   │   │  │   (Firebird)   │  │  ← IP: 192.168.1.50 (LOCAL)             │   │
│   │   │  └────────────────┘  │                                          │   │
│   │   └──────────────────────┘                                          │   │
│   │              │                                                       │   │
│   │              │ Red local                                            │   │
│   │              ▼                                                       │   │
│   │   ┌──────────────────────┐                                          │   │
│   │   │    Router Telmex     │                                          │   │
│   │   │  • NAT habilitado    │                                          │   │
│   │   │  • Sin IP pública    │                                          │   │
│   │   │  • Firewall activo   │                                          │   │
│   │   └──────────┬───────────┘                                          │   │
│   │              │                                                       │   │
│   │              ▼                                                       │   │
│   │         🌐 Internet                                                  │   │
│   │              │                                                       │   │
│   │              ▼                                                       │   │
│   │   ┌──────────────────────┐                                          │   │
│   │   │   IAvoqado Cloud     │                                          │   │
│   │   │                      │  ❌ NO puede conectarse a 192.168.1.50   │   │
│   │   └──────────────────────┘                                          │   │
│   │                                                                      │   │
│   └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│   Abrir puertos en el router NO es opción:                                  │
│   • Usuarios no saben hacerlo                                               │
│   • Inseguro                                                                │
│   • IP dinámica cambia                                                      │
│   • Soporte técnico nightmare                                               │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2B.2 La Solución: IAvoqado Agent

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    SOLUCIÓN: IAVOQADO AGENT                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   El Agent inicia conexión SALIENTE (no requiere puertos abiertos)          │
│                                                                              │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                                                                      │   │
│   │   🏪 Restaurante "El Güero"                                         │   │
│   │                                                                      │   │
│   │   ┌──────────────────────┐     ┌──────────────────────┐            │   │
│   │   │  SoftRestaurant      │     │   IAvoqado Agent     │            │   │
│   │   │  (Firebird local)    │◀───▶│   (app pequeña)      │            │   │
│   │   └──────────────────────┘     └──────────┬───────────┘            │   │
│   │                                           │                         │   │
│   │                                           │ WebSocket (OUTBOUND)    │   │
│   │                                           │ wss://api.iavoqado.com  │   │
│   │                                           │                         │   │
│   │   ┌──────────────────────┐               │                         │   │
│   │   │    Router Telmex     │               │                         │   │
│   │   │  ✅ Conexión saliente│◀──────────────┘                         │   │
│   │   │     permitida        │                                          │   │
│   │   └──────────┬───────────┘                                          │   │
│   │              │                                                       │   │
│   └──────────────┼──────────────────────────────────────────────────────┘   │
│                  │                                                          │
│                  ▼                                                          │
│             🌐 Internet                                                     │
│                  │                                                          │
│                  ▼                                                          │
│   ┌──────────────────────────────────────────────────────────────────────┐  │
│   │                                                                       │  │
│   │   IAvoqado Cloud                                                      │  │
│   │   ┌─────────────────┐                                                │  │
│   │   │  WebSocket Hub  │◀─── Conexión persistente del Agent            │  │
│   │   └────────┬────────┘                                                │  │
│   │            │                                                          │  │
│   │            ▼                                                          │  │
│   │   ┌─────────────────┐     ┌─────────────────┐                        │  │
│   │   │  Query Router   │────▶│  Schema Registry │                        │  │
│   │   └─────────────────┘     └─────────────────┘                        │  │
│   │                                                                       │  │
│   └──────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2B.3 Arquitectura del Agent

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         IAVOQADO AGENT                                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   Tecnología: Electron (multiplataforma) o Tauri (más ligero)               │
│   Tamaño: ~50MB instalador                                                  │
│   Recursos: <100MB RAM, <1% CPU idle                                        │
│                                                                              │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                                                                      │   │
│   │   COMPONENTES DEL AGENT                                             │   │
│   │                                                                      │   │
│   │   ┌─────────────────┐                                               │   │
│   │   │  Auto-Discovery │  Detecta SoftRestaurant, Aspel, etc.         │   │
│   │   │                 │  automáticamente al instalarse                │   │
│   │   └─────────────────┘                                               │   │
│   │            │                                                         │   │
│   │            ▼                                                         │   │
│   │   ┌─────────────────┐                                               │   │
│   │   │  DB Connector   │  Drivers para Firebird, SQL Server Express,  │   │
│   │   │                 │  MySQL local, SQLite, etc.                    │   │
│   │   └─────────────────┘                                               │   │
│   │            │                                                         │   │
│   │            ▼                                                         │   │
│   │   ┌─────────────────┐                                               │   │
│   │   │  WebSocket      │  Conexión persistente a IAvoqado Cloud       │   │
│   │   │  Client         │  Reconexión automática                        │   │
│   │   └─────────────────┘                                               │   │
│   │            │                                                         │   │
│   │            ▼                                                         │   │
│   │   ┌─────────────────┐                                               │   │
│   │   │  Query Executor │  Recibe SQL, ejecuta local, envía resultado  │   │
│   │   └─────────────────┘                                               │   │
│   │            │                                                         │   │
│   │            ▼                                                         │   │
│   │   ┌─────────────────┐                                               │   │
│   │   │  Sync Manager   │  (Opcional) Sync periódico para históricos   │   │
│   │   │                 │  si se decide estrategia híbrida              │   │
│   │   └─────────────────┘                                               │   │
│   │                                                                      │   │
│   └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│   Flujo de Query:                                                           │
│   ───────────────                                                           │
│   1. Usuario pregunta en IAvoqado Cloud                                     │
│   2. Cloud genera SQL usando Schema Registry                                │
│   3. Cloud envía SQL al Agent via WebSocket                                 │
│   4. Agent ejecuta SQL en BD local (SoftRestaurant)                        │
│   5. Agent envía resultado a Cloud via WebSocket                           │
│   6. Cloud muestra resultado al usuario                                     │
│                                                                              │
│   Latencia típica: 1-3 segundos                                            │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2B.4 Protocolo WebSocket

```typescript
// Mensajes Cloud → Agent
interface CloudToAgentMessage {
  type: 'introspect' | 'query' | 'ping';
  id: string;  // Para correlacionar respuesta
  payload: {
    sql?: string;
    timeout?: number;
  };
}

// Mensajes Agent → Cloud
interface AgentToCloudMessage {
  type: 'introspect_result' | 'query_result' | 'pong' | 'error' | 'status';
  id: string;  // Correlación con request
  payload: {
    success: boolean;
    data?: any;
    error?: string;
    executionTimeMs?: number;
  };
}

// Ejemplo de flujo
// ================

// 1. Agent conecta
// Agent → Cloud: { type: 'status', payload: { agentVersion: '1.0', dbType: 'firebird', dbVersion: '3.0' } }

// 2. Cloud solicita introspección
// Cloud → Agent: { type: 'introspect', id: 'intr_001' }
// Agent → Cloud: { type: 'introspect_result', id: 'intr_001', payload: { success: true, data: { tables: [...], columns: [...] } } }

// 3. Usuario hace query
// Cloud → Agent: { type: 'query', id: 'q_001', payload: { sql: 'SELECT SUM(total) FROM ventas WHERE fecha = CURRENT_DATE' } }
// Agent → Cloud: { type: 'query_result', id: 'q_001', payload: { success: true, data: { rows: [[12450.00]], columns: ['total'] } } }
```

### 2B.5 Estrategia Híbrida (Opcional)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    ESTRATEGIA HÍBRIDA (OPCIONAL)                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   Para mejor experiencia, el Agent puede hacer AMBAS cosas:                 │
│                                                                              │
│   1. QUERY DIRECTO (default)                                                │
│      ─────────────────────                                                  │
│      • Todas las queries van directo a la BD local                         │
│      • Datos siempre frescos                                                │
│      • Requiere Agent online                                                │
│                                                                              │
│   2. SYNC PERIÓDICO (opcional, background)                                  │
│      ──────────────────────────────────                                     │
│      • Agent sincroniza datos cada 15-30 min a nuestro DuckDB              │
│      • Para queries históricas cuando Agent está offline                   │
│      • "¿Cómo fueron las ventas del mes pasado?" funciona 24/7             │
│                                                                              │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                                                                      │   │
│   │   Query Classification:                                              │   │
│   │                                                                      │   │
│   │   "¿Cuántas mesas ocupadas tengo?"                                  │   │
│   │   → Tipo: REAL-TIME                                                  │   │
│   │   → Estrategia: Query directo via Agent                             │   │
│   │   → Si Agent offline: "Agent no conectado"                          │   │
│   │                                                                      │   │
│   │   "¿Cuáles fueron mis ventas de diciembre?"                         │   │
│   │   → Tipo: HISTÓRICO                                                  │   │
│   │   → Estrategia: Usar datos sincronizados (DuckDB)                   │   │
│   │   → Funciona aunque Agent esté offline                              │   │
│   │                                                                      │   │
│   └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│   NOTA: Para MVP de Fase 2B, empezar solo con Query Directo.               │
│         Agregar Sync después si hay demanda.                                │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2B.6 Lo que se construye en Fase 2B

| Componente | Descripción | Tecnología |
|------------|-------------|------------|
| IAvoqado Agent | App de escritorio | Tauri (Rust + Web) |
| Agent Auto-Discovery | Detectar BD locales | Rust |
| Agent DB Connectors | Firebird, SQL Server Express | Rust |
| Agent WebSocket Client | Conexión persistente | Rust |
| Cloud WebSocket Hub | Manejar conexiones de agents | Hono + ws |
| Agent Query Executor | Ejecutar SQL en BD local | Rust |
| UI: Agent Status | Mostrar si agent está conectado | React |
| UI: Agent Download | Página para descargar agent | Next.js |

---

## Resumen: Matriz de Decisión por Tipo de Fuente

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    MATRIZ DE DECISIÓN                                        │
├───────────────────┬──────────────────┬──────────────────┬───────────────────┤
│ Tipo de Fuente    │ ¿Cómo conecta?   │ ¿Dónde ejecuta?  │ Fase              │
├───────────────────┼──────────────────┼──────────────────┼───────────────────┤
│                   │                  │                  │                   │
│ Archivos          │ Upload           │ DuckDB nuestro   │ FASE 1 (MVP)      │
│ (Excel, CSV)      │                  │                  │                   │
│                   │                  │                  │                   │
├───────────────────┼──────────────────┼──────────────────┼───────────────────┤
│                   │                  │                  │                   │
│ BD en la Nube     │ URL de conexión  │ BD del cliente   │ FASE 2A           │
│ (MySQL, PG en     │ (directa)        │ (query directo)  │                   │
│ AWS/Railway/etc)  │                  │                  │                   │
│                   │                  │                  │                   │
├───────────────────┼──────────────────┼──────────────────┼───────────────────┤
│                   │                  │                  │                   │
│ BD Local          │ Agent +          │ BD del cliente   │ FASE 2B           │
│ (SoftRestaurant,  │ WebSocket        │ (via Agent)      │                   │
│ Aspel, ContPAQ)   │                  │                  │                   │
│                   │                  │                  │                   │
├───────────────────┼──────────────────┼──────────────────┼───────────────────┤
│                   │                  │                  │                   │
│ APIs/SaaS         │ OAuth +          │ DuckDB nuestro   │ FASE 3            │
│ (Shopify, Toast)  │ Sync             │ (sync periódico) │ (post-launch)     │
│                   │                  │                  │                   │
└───────────────────┴──────────────────┴──────────────────┴───────────────────┘
```

---

## 4. Project Structure (Detallada)

```
iavoqado/
├── apps/
│   ├── api-gateway/
│   │   ├── src/
│   │   │   ├── index.ts                 # Entry point
│   │   │   ├── routes/
│   │   │   │   ├── auth.ts              # /auth/*
│   │   │   │   ├── projects.ts          # /projects/*
│   │   │   │   ├── upload.ts            # /upload/*
│   │   │   │   ├── connections.ts       # /connections/* (NUEVO - DB connections)
│   │   │   │   ├── query.ts             # /query/*
│   │   │   │   ├── onboarding.ts        # /onboarding/*
│   │   │   │   └── health.ts            # /health
│   │   │   ├── middleware/
│   │   │   │   ├── auth.ts              # JWT validation
│   │   │   │   ├── rateLimit.ts         # Rate limiting
│   │   │   │   └── tenant.ts            # Multi-tenancy
│   │   │   ├── services/
│   │   │   │   ├── analytics.ts         # Calls to Python engine
│   │   │   │   ├── storage.ts           # R2 operations
│   │   │   │   └── secrets.ts           # Secrets manager (NUEVO)
│   │   │   └── lib/
│   │   │       ├── env.ts               # Environment config
│   │   │       └── errors.ts            # Error handling
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   ├── analytics-engine/
│   │   ├── app/
│   │   │   ├── main.py                  # FastAPI app
│   │   │   ├── api/
│   │   │   │   ├── discovery.py         # /discovery/*
│   │   │   │   ├── connections.py       # /connections/* (NUEVO)
│   │   │   │   ├── query.py             # /query/*
│   │   │   │   ├── onboarding.py        # /onboarding/*
│   │   │   │   └── health.py            # /health
│   │   │   ├── services/
│   │   │   │   ├── discovery/
│   │   │   │   │   ├── document.py      # Phase 1: Document Discovery (files)
│   │   │   │   │   ├── database.py      # Phase 1b: Database Discovery (NUEVO)
│   │   │   │   │   ├── schema.py        # Phase 2: Schema Inference
│   │   │   │   │   ├── semantic.py      # Phase 3: Semantic Discovery
│   │   │   │   │   ├── vertical.py      # Phase 4: Vertical Detection
│   │   │   │   │   ├── business.py      # Phase 5: Business Logic
│   │   │   │   │   ├── db_builder.py    # Phase 6: DuckDB Construction (files only)
│   │   │   │   │   └── registry.py      # Phase 7: Schema Registry
│   │   │   │   ├── connectors/          # (NUEVO - Database connectors)
│   │   │   │   │   ├── base.py          # Base connector interface
│   │   │   │   │   ├── mysql.py         # MySQL connector
│   │   │   │   │   ├── postgresql.py    # PostgreSQL connector
│   │   │   │   │   ├── sqlserver.py     # SQL Server connector
│   │   │   │   │   ├── bigquery.py      # BigQuery connector
│   │   │   │   │   ├── snowflake.py     # Snowflake connector
│   │   │   │   │   └── introspection.py # Schema introspection queries
│   │   │   │   ├── integrations/        # (NUEVO - POS/ERP integrations)
│   │   │   │   │   ├── base.py          # Base integration interface
│   │   │   │   │   ├── softrestaurant.py
│   │   │   │   │   ├── aspel.py
│   │   │   │   │   └── shopify.py
│   │   │   │   ├── onboarding/
│   │   │   │   │   ├── questions.py     # Generate contextual questions
│   │   │   │   │   └── context.py       # Process user answers
│   │   │   │   ├── ingestion/
│   │   │   │   │   ├── incremental.py   # Re-upload handling
│   │   │   │   │   ├── dedup.py         # Deduplication logic
│   │   │   │   │   └── lineage.py       # Data source tracking
│   │   │   │   ├── query/
│   │   │   │   │   ├── router.py        # Model tier routing
│   │   │   │   │   ├── generator.py     # Text-to-SQL generation
│   │   │   │   │   ├── validator.py     # 5-layer validation
│   │   │   │   │   ├── executor.py      # Multi-source executor (UPDATED)
│   │   │   │   │   └── executor_remote.py  # Remote DB executor (NUEVO)
│   │   │   │   └── llm/
│   │   │   │       ├── client.py        # Multi-model client
│   │   │   │       ├── router.py        # Model selection logic
│   │   │   │       └── prompts.py       # All prompts
│   │   │   ├── models/
│   │   │   │   ├── schema_registry.py   # Pydantic models
│   │   │   │   ├── data_source.py       # Data source models (NUEVO)
│   │   │   │   ├── connection.py        # DB connection models (NUEVO)
│   │   │   │   ├── business_context.py  # User context models
│   │   │   │   ├── vertical.py          # Vertical definitions
│   │   │   │   └── query.py             # Query models
│   │   │   └── utils/
│   │   │       ├── excel.py             # Excel parsing
│   │   │       ├── duckdb.py            # DuckDB helpers
│   │   │       ├── storage.py           # R2/S3 helpers
│   │   │       └── crypto.py            # Encryption helpers (NUEVO)
│   │   ├── requirements.txt
│   │   └── pyproject.toml
│   │
│   └── web/
│       ├── app/
│       │   ├── layout.tsx
│       │   ├── page.tsx                 # Landing/Login
│       │   ├── (auth)/
│       │   │   ├── login/page.tsx
│       │   │   └── register/page.tsx
│       │   ├── (dashboard)/
│       │   │   ├── layout.tsx           # Dashboard layout
│       │   │   ├── page.tsx             # Dashboard home
│       │   │   ├── projects/
│       │   │   │   ├── page.tsx         # List projects
│       │   │   │   ├── new/
│       │   │   │   │   ├── page.tsx     # Step 1: Basic info
│       │   │   │   │   ├── onboarding/page.tsx  # Step 2: Questions (NUEVO)
│       │   │   │   │   ├── upload/page.tsx      # Step 3: Upload files
│       │   │   │   │   └── context/page.tsx     # Step 4: Contextual Qs (NUEVO)
│       │   │   │   └── [id]/
│       │   │   │       ├── page.tsx     # Project detail + chat
│       │   │   │       ├── upload/page.tsx      # Add more files
│       │   │   │       └── settings/page.tsx
│       │   │   └── settings/page.tsx    # User settings
│       │   └── api/                     # API routes (if needed)
│       ├── components/
│       │   ├── ui/                      # shadcn components
│       │   ├── chat/
│       │   │   ├── ChatInterface.tsx
│       │   │   ├── MessageBubble.tsx
│       │   │   └── QueryInput.tsx
│       │   ├── onboarding/              # (NUEVO)
│       │   │   ├── VerticalSelector.tsx
│       │   │   ├── OnboardingQuestion.tsx
│       │   │   └── ContextualQuestions.tsx
│       │   ├── upload/
│       │   │   ├── FileUploader.tsx
│       │   │   ├── DiscoveryProgress.tsx
│       │   │   └── ReuploadHandler.tsx  # (NUEVO)
│       │   └── visualizations/
│       │       ├── DataTable.tsx
│       │       └── SimpleChart.tsx
│       ├── lib/
│       │   ├── api.ts                   # API client
│       │   └── utils.ts
│       ├── package.json
│       └── tailwind.config.ts
│
├── packages/
│   ├── shared-types/
│   │   ├── src/
│   │   │   ├── index.ts
│   │   │   ├── api.ts                   # API request/response types
│   │   │   ├── project.ts               # Project types
│   │   │   ├── query.ts                 # Query types
│   │   │   ├── schema-registry.ts       # Schema Registry types
│   │   │   ├── business-context.ts      # Business context types (NUEVO)
│   │   │   └── vertical.ts              # Vertical types (NUEVO)
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   ├── database/
│   │   ├── src/
│   │   │   ├── index.ts
│   │   │   ├── client.ts                # Turso client
│   │   │   ├── schema.ts                # Drizzle schema
│   │   │   └── migrations/
│   │   ├── drizzle.config.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   └── llm-client/
│       ├── src/
│       │   ├── index.ts
│       │   ├── providers/
│       │   │   ├── openai.ts
│       │   │   ├── anthropic.ts
│       │   │   └── google.ts
│       │   ├── router.ts                # Model routing logic
│       │   └── tracker.ts               # Cost/performance tracking (NUEVO)
│       ├── package.json
│       └── tsconfig.json
│
├── config/
│   ├── models.yaml                      # LLM model configuration (NUEVO)
│   └── verticals/                       # Vertical knowledge (NUEVO)
│       ├── restaurant.yaml
│       ├── retail.yaml
│       ├── beauty.yaml
│       └── services.yaml
│
├── docker/
│   ├── docker-compose.yml
│   ├── Dockerfile.api-gateway
│   └── Dockerfile.analytics-engine
│
├── .env.example
├── turbo.json
├── package.json
└── README.md
```

---

## 5. Database Schemas

### 5.1 Turso/SQLite Schema (Metadata)

```sql
-- packages/database/src/schema.sql

-- Users
CREATE TABLE users (
  id TEXT PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  name TEXT,
  password_hash TEXT,
  created_at INTEGER DEFAULT (unixepoch()),
  updated_at INTEGER DEFAULT (unixepoch())
);

-- Projects (one per "analysis context")
CREATE TABLE projects (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  description TEXT,
  
  -- Vertical & Scale
  vertical TEXT DEFAULT 'general',        -- 'restaurant', 'retail', 'beauty', 'services', 'general'
  vertical_confidence REAL,               -- 0-1, confidence of detection
  infra_tier TEXT DEFAULT 'edge',         -- 'edge', 'standard', 'enterprise'
  
  -- Status
  status TEXT DEFAULT 'onboarding',       -- 'onboarding', 'processing', 'ready', 'error'
  onboarding_step TEXT DEFAULT 'basic',   -- 'basic', 'upload', 'context', 'complete'
  
  -- Data
  schema_registry JSON,                   -- The Schema Registry
  business_context JSON,                  -- User-provided context from onboarding
  duckdb_path TEXT,                       -- Path to DuckDB file in R2
  
  -- Stats
  total_rows INTEGER DEFAULT 0,
  total_size_mb REAL DEFAULT 0,
  table_count INTEGER DEFAULT 0,
  
  created_at INTEGER DEFAULT (unixepoch()),
  updated_at INTEGER DEFAULT (unixepoch())
);

-- Data Sources (unified: files, databases, integrations)
CREATE TABLE data_sources (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  
  -- Type: 'file', 'database', 'integration', 'data_warehouse'
  source_type TEXT NOT NULL DEFAULT 'file',
  name TEXT NOT NULL,                      -- Display name
  
  -- For files
  original_filename TEXT,
  file_type TEXT,                          -- 'xlsx', 'xls', 'csv', 'tsv', 'pdf', 'docx', 'doc', 'jpg', 'png', 'txt'
  mime_type TEXT,                          -- e.g., 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
  file_hash TEXT,                          -- For duplicate detection
  file_size INTEGER,
  storage_path TEXT,                       -- Path in R2
  
  -- What was extracted from the file
  has_data_tables INTEGER DEFAULT 0,       -- 1 if tables were extracted → DuckDB
  has_context INTEGER DEFAULT 0,           -- 1 if text/context was extracted → Vector Store
  tables_extracted JSON,                   -- ['ventas', 'productos'] - names of tables created
  context_chunks INTEGER DEFAULT 0,        -- Number of text chunks stored in vector DB
  
  -- OCR/Processing info (for images/scanned PDFs)
  ocr_processed INTEGER DEFAULT 0,
  ocr_confidence REAL,                     -- Average OCR confidence score
  detected_document_type TEXT,             -- 'ticket', 'factura', 'menu', 'contrato', 'other'
  
  -- For database connections (references db_connections table)
  connection_id TEXT REFERENCES db_connections(id),
  
  -- For integrations
  integration_type TEXT,                   -- 'softrestaurant', 'aspel', 'shopify'
  integration_config JSON,                 -- Encrypted credentials reference
  sync_frequency TEXT,                     -- 'realtime', 'hourly', 'daily', 'manual'
  last_sync_at INTEGER,
  
  -- Classification (applies to all types)
  detected_vertical TEXT,                  -- 'restaurant', 'retail', 'beauty', 'services'
  detected_data_type TEXT,                 -- 'ventas', 'inventario', 'citas', etc.
  target_table TEXT,                       -- Table name in schema registry
  action_taken TEXT,                       -- 'APPEND', 'REPLACE', 'NEW_TABLE', 'CONTEXT_ONLY', 'DIRECT_QUERY'
  
  -- Metadata
  row_count INTEGER,
  table_count INTEGER,                     -- For sources with multiple tables
  date_range_start TEXT,
  date_range_end TEXT,
  
  -- Status
  status TEXT DEFAULT 'pending',           -- 'pending', 'uploading', 'processing', 'extracting', 'ready', 'error'
  processing_stage TEXT,                   -- 'parsing', 'ocr', 'table_detection', 'discovery', 'embedding', 'complete'
  discovery_result JSON,
  error_message TEXT,
  
  processed_at INTEGER,
  created_at INTEGER DEFAULT (unixepoch()),
  updated_at INTEGER DEFAULT (unixepoch())
);

-- Context Store (for RAG - text chunks with embeddings)
CREATE TABLE context_chunks (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  data_source_id TEXT NOT NULL REFERENCES data_sources(id) ON DELETE CASCADE,
  
  -- Content
  content TEXT NOT NULL,                   -- The actual text chunk
  chunk_index INTEGER NOT NULL,            -- Order within the document
  
  -- Metadata
  source_page INTEGER,                     -- Page number (for PDF)
  source_section TEXT,                     -- Section/heading name
  
  -- Embedding (stored as blob or in vector extension)
  embedding BLOB,                          -- Vector embedding (binary)
  embedding_model TEXT,                    -- 'text-embedding-3-small', etc.
  
  created_at INTEGER DEFAULT (unixepoch())
);

-- Index for vector similarity search (if using SQLite VSS extension)
-- CREATE VIRTUAL TABLE context_chunks_vss USING vss0(embedding(1536));

-- Database Connections (for external databases)
CREATE TABLE db_connections (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  
  -- Connection type: 'cloud' (direct) or 'local' (via agent)
  connection_type TEXT NOT NULL DEFAULT 'cloud',  -- 'cloud', 'local'
  agent_id TEXT REFERENCES agents(id),            -- Required if connection_type = 'local'
  
  -- Connection info
  name TEXT NOT NULL,                      -- Display name
  driver TEXT NOT NULL,                    -- 'mysql', 'postgresql', 'sqlserver', 'firebird', 'bigquery', 'snowflake'
  host TEXT,                               -- For cloud: actual host. For local: localhost or path
  port INTEGER,
  database_name TEXT,
  username TEXT,
  schema_name TEXT,                        -- For PostgreSQL, Snowflake
  
  -- Security (password stored in secrets manager)
  password_secret_id TEXT,                 -- Reference to secrets manager
  ssl_enabled INTEGER DEFAULT 1,
  ssl_ca_secret_id TEXT,                   -- CA certificate if needed
  
  -- SSH Tunnel (optional, for cloud databases behind firewall)
  ssh_tunnel_enabled INTEGER DEFAULT 0,
  ssh_host TEXT,
  ssh_port INTEGER,
  ssh_username TEXT,
  ssh_key_secret_id TEXT,
  
  -- Connection options
  connection_options JSON,                 -- Driver-specific options
  
  -- Introspection results
  introspection_result JSON,               -- Tables, columns, relationships, triggers
  tables_discovered INTEGER,
  columns_discovered INTEGER,
  relationships_discovered INTEGER,
  triggers_discovered INTEGER,
  stored_procedures_discovered INTEGER,
  
  -- Status
  status TEXT DEFAULT 'pending',           -- 'pending', 'testing', 'connected', 'introspecting', 'ready', 'error'
  last_connected_at INTEGER,
  last_introspected_at INTEGER,
  error_message TEXT,
  
  created_at INTEGER DEFAULT (unixepoch()),
  updated_at INTEGER DEFAULT (unixepoch())
);

-- Agents (for local database connections)
CREATE TABLE agents (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  
  -- Agent info
  name TEXT NOT NULL,                      -- Display name (e.g., "Computadora del POS")
  agent_key TEXT UNIQUE NOT NULL,          -- Unique key for agent authentication
  agent_secret_hash TEXT NOT NULL,         -- Hashed secret for authentication
  
  -- Agent metadata (reported by agent)
  agent_version TEXT,
  os_type TEXT,                            -- 'windows', 'macos', 'linux'
  os_version TEXT,
  hostname TEXT,
  
  -- Detected databases (reported by agent)
  detected_databases JSON,                 -- [{ type: 'softrestaurant', path: '...', version: '...' }]
  
  -- Connection status
  status TEXT DEFAULT 'pending',           -- 'pending', 'online', 'offline'
  last_seen_at INTEGER,
  last_ip TEXT,
  
  -- WebSocket connection (managed by server, not stored)
  -- websocket_id is ephemeral, not in DB
  
  created_at INTEGER DEFAULT (unixepoch()),
  updated_at INTEGER DEFAULT (unixepoch())
);

-- Onboarding Questions (user answers)
CREATE TABLE onboarding_answers (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  
  question_id TEXT NOT NULL,              -- Reference to question template
  question_text TEXT NOT NULL,            -- The actual question asked
  answer_value TEXT NOT NULL,             -- User's answer
  answer_type TEXT NOT NULL,              -- 'select', 'multi-select', 'text', 'mapping'
  
  -- Context
  applies_to TEXT,                        -- Column or table this applies to
  phase TEXT NOT NULL,                    -- 'universal', 'contextual'
  
  created_at INTEGER DEFAULT (unixepoch())
);

-- Queries (chat history)
CREATE TABLE queries (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  
  -- Query
  user_question TEXT NOT NULL,
  generated_sql TEXT,
  model_used TEXT,
  model_tier TEXT,                        -- 'simple', 'complex', 'analytical'
  
  -- Result
  confidence_score REAL,
  result JSON,
  execution_time_ms INTEGER,
  
  -- Feedback
  is_correct INTEGER,                     -- User feedback: 1 = correct, 0 = incorrect, NULL = no feedback
  feedback_comment TEXT,
  
  -- Cost tracking
  input_tokens INTEGER,
  output_tokens INTEGER,
  cost_usd REAL,
  
  error_message TEXT,
  created_at INTEGER DEFAULT (unixepoch())
);

-- Indexes
CREATE INDEX idx_projects_user_id ON projects(user_id);
CREATE INDEX idx_projects_vertical ON projects(vertical);
CREATE INDEX idx_data_sources_project_id ON data_sources(project_id);
CREATE INDEX idx_data_sources_hash ON data_sources(file_hash);
CREATE INDEX idx_onboarding_project_id ON onboarding_answers(project_id);
CREATE INDEX idx_queries_project_id ON queries(project_id);
CREATE INDEX idx_queries_created_at ON queries(created_at);
CREATE INDEX idx_queries_model_used ON queries(model_used);
```

### 5.2 Drizzle Schema (TypeScript)

```typescript
// packages/database/src/schema.ts

import { sqliteTable, text, integer, real } from 'drizzle-orm/sqlite-core';
import { createId } from '@paralleldrive/cuid2';

export const users = sqliteTable('users', {
  id: text('id').primaryKey().$defaultFn(() => createId()),
  email: text('email').unique().notNull(),
  name: text('name'),
  passwordHash: text('password_hash'),
  createdAt: integer('created_at', { mode: 'timestamp' }).$defaultFn(() => new Date()),
  updatedAt: integer('updated_at', { mode: 'timestamp' }).$defaultFn(() => new Date()),
});

export const projects = sqliteTable('projects', {
  id: text('id').primaryKey().$defaultFn(() => createId()),
  userId: text('user_id').notNull().references(() => users.id, { onDelete: 'cascade' }),
  name: text('name').notNull(),
  description: text('description'),
  
  // Vertical & Scale
  vertical: text('vertical').default('general'),
  verticalConfidence: real('vertical_confidence'),
  infraTier: text('infra_tier').default('edge'),
  
  // Status
  status: text('status').default('onboarding'),
  onboardingStep: text('onboarding_step').default('basic'),
  
  // Data
  schemaRegistry: text('schema_registry', { mode: 'json' }),
  businessContext: text('business_context', { mode: 'json' }),
  duckdbPath: text('duckdb_path'),
  
  // Stats
  totalRows: integer('total_rows').default(0),
  totalSizeMb: real('total_size_mb').default(0),
  tableCount: integer('table_count').default(0),
  
  createdAt: integer('created_at', { mode: 'timestamp' }).$defaultFn(() => new Date()),
  updatedAt: integer('updated_at', { mode: 'timestamp' }).$defaultFn(() => new Date()),
});

export const dataSources = sqliteTable('data_sources', {
  id: text('id').primaryKey().$defaultFn(() => createId()),
  projectId: text('project_id').notNull().references(() => projects.id, { onDelete: 'cascade' }),
  
  originalFilename: text('original_filename').notNull(),
  fileType: text('file_type').notNull(),
  fileHash: text('file_hash').notNull(),
  fileSize: integer('file_size'),
  
  detectedType: text('detected_type'),
  targetTable: text('target_table'),
  actionTaken: text('action_taken'),
  
  rowCount: integer('row_count'),
  dateRangeStart: text('date_range_start'),
  dateRangeEnd: text('date_range_end'),
  
  status: text('status').default('uploaded'),
  discoveryResult: text('discovery_result', { mode: 'json' }),
  errorMessage: text('error_message'),
  
  processedAt: integer('processed_at', { mode: 'timestamp' }),
  createdAt: integer('created_at', { mode: 'timestamp' }).$defaultFn(() => new Date()),
});

export const onboardingAnswers = sqliteTable('onboarding_answers', {
  id: text('id').primaryKey().$defaultFn(() => createId()),
  projectId: text('project_id').notNull().references(() => projects.id, { onDelete: 'cascade' }),
  
  questionId: text('question_id').notNull(),
  questionText: text('question_text').notNull(),
  answerValue: text('answer_value').notNull(),
  answerType: text('answer_type').notNull(),
  
  appliesTo: text('applies_to'),
  phase: text('phase').notNull(),
  
  createdAt: integer('created_at', { mode: 'timestamp' }).$defaultFn(() => new Date()),
});

export const queries = sqliteTable('queries', {
  id: text('id').primaryKey().$defaultFn(() => createId()),
  projectId: text('project_id').notNull().references(() => projects.id, { onDelete: 'cascade' }),
  
  userQuestion: text('user_question').notNull(),
  generatedSql: text('generated_sql'),
  modelUsed: text('model_used'),
  modelTier: text('model_tier'),
  
  confidenceScore: real('confidence_score'),
  result: text('result', { mode: 'json' }),
  executionTimeMs: integer('execution_time_ms'),
  
  isCorrect: integer('is_correct'),
  feedbackComment: text('feedback_comment'),
  
  inputTokens: integer('input_tokens'),
  outputTokens: integer('output_tokens'),
  costUsd: real('cost_usd'),
  
  errorMessage: text('error_message'),
  createdAt: integer('created_at', { mode: 'timestamp' }).$defaultFn(() => new Date()),
});
```

---

## 5.5 Business Discovery Engine

### Visión General

El Discovery NO es solo "parsear archivos". Es el proceso de **entender completamente un negocio** analizando todos sus archivos y documentos.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    BUSINESS DISCOVERY ENGINE                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   INPUT: Usuario sube TODOS sus archivos                                    │
│   ─────────────────────────────────────                                     │
│                                                                              │
│   DATOS OPERATIVOS           DOCUMENTOS DE CONOCIMIENTO                     │
│   ─────────────────           ──────────────────────────                    │
│   📊 ventas_2024.xlsx        📄 contrato_coca_cola.pdf                      │
│   📊 inventario.csv          📄 contrato_bimbo.pdf                          │
│   📊 empleados.xlsx          📄 manual_empleados.docx                       │
│   📊 estado_cuenta.pdf       📄 recetas.docx                                │
│   🖼️ tickets.jpg             📄 politica_devoluciones.docx                  │
│                               📄 menu.pdf                                    │
│                               📄 notas.txt                                   │
│                                                                              │
│   ═══════════════════════════════════════════════════════════════════════   │
│                                                                              │
│   PASO 1: FILE PROCESSING                                                   │
│   ───────────────────────                                                   │
│   Para cada archivo:                                                         │
│   • Detectar tipo (mime + extensión)                                        │
│   • Si tiene tablas → Extraer a DataFrames                                  │
│   • Si tiene texto → Extraer y chunkear                                     │
│   • Si es imagen → OCR, detectar tipo de documento                          │
│                                                                              │
│   PASO 2: VERTICAL DETECTION                                                │
│   ──────────────────────────                                                │
│   Analizar contenido para detectar tipo de negocio:                         │
│   • Columnas como "mesero", "propina", "mesa" → Restaurante                 │
│   • Columnas como "talla", "color", "sku" → Retail                          │
│   • Palabras en documentos: "platillo", "receta" → Restaurante              │
│                                                                              │
│   PASO 3: ENTITY EXTRACTION (de documentos)                                 │
│   ─────────────────────────────────────────                                 │
│                                                                              │
│   De contrato_coca_cola.pdf extraer:                                        │
│   ┌─────────────────────────────────────────────────────────────────────┐  │
│   │ ENTIDAD: Proveedor                                                   │  │
│   │ • Nombre: "Coca-Cola FEMSA"                                          │  │
│   │ • Tipo: Bebidas                                                      │  │
│   │ • Términos pago: 30 días                                             │  │
│   │ • Descuento pronto pago: 5%                                          │  │
│   │ • Mínimo pedido: $5,000                                              │  │
│   │ • Contacto: Juan Pérez, 555-1234                                     │  │
│   │                                                                      │  │
│   │ ACCIÓN: Crear registro en tabla "proveedores"                       │  │
│   │ ACCIÓN: Indexar contrato completo en Knowledge Base                 │  │
│   └─────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│   De recetas.docx extraer:                                                  │
│   ┌─────────────────────────────────────────────────────────────────────┐  │
│   │ ENTIDADES: Recetas                                                   │  │
│   │                                                                      │  │
│   │ Receta: "Tacos al Pastor"                                           │  │
│   │ • Ingredientes:                                                      │  │
│   │   - Carne de cerdo: 200g                                            │  │
│   │   - Tortilla: 5 piezas                                              │  │
│   │   - Piña: 50g                                                       │  │
│   │                                                                      │  │
│   │ ACCIÓN: Crear tabla "recetas" con ingredientes                      │  │
│   │ ACCIÓN: Relacionar ingredientes con tabla "inventario"              │  │
│   │ ACCIÓN: Indexar receta completa en Knowledge Base                   │  │
│   └─────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│   De manual_empleados.docx extraer:                                         │
│   ┌─────────────────────────────────────────────────────────────────────┐  │
│   │ BUSINESS RULES:                                                      │  │
│   │ • "3 faltas injustificadas = causa de despido"                      │  │
│   │ • "Propinas: 70% mesero, 30% cocina"                                │  │
│   │ • "Descuento empleados: 20%"                                         │  │
│   │                                                                      │  │
│   │ ACCIÓN: Guardar como Business Rules                                 │  │
│   │ ACCIÓN: Indexar documento en Knowledge Base                         │  │
│   └─────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│   PASO 4: RELATIONSHIP DETECTION                                            │
│   ──────────────────────────────                                            │
│   • ventas.cliente_id → clientes.id                                         │
│   • ventas.empleado_id → empleados.id                                       │
│   • inventario.proveedor → proveedores.nombre                               │
│   • recetas.ingrediente → inventario.producto                               │
│   • menu.producto → recetas.nombre                                          │
│                                                                              │
│   PASO 5: CONFIRMATION QUESTIONS                                            │
│   ──────────────────────────────                                            │
│   "En ventas.xlsx hay columna 'Emp'. ¿Es el ID del empleado?"              │
│   "Tu receta usa 'carne de cerdo'. En inventario hay 'Cerdo kg'. ¿Son      │
│    lo mismo?"                                                               │
│   "Encontré proveedores Coca-Cola y Bimbo. ¿Tienes más?"                   │
│                                                                              │
│   ═══════════════════════════════════════════════════════════════════════   │
│                                                                              │
│   OUTPUT: Business Context                                                  │
│   ────────────────────────                                                  │
│                                                                              │
│   ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐            │
│   │ Schema Registry │  │  Knowledge Base │  │ Business Rules  │            │
│   │                 │  │                 │  │                 │            │
│   │ Tablas:         │  │ Documentos      │  │ • Reglas RRHH   │            │
│   │ • ventas        │  │ indexados en    │  │ • Términos pago │            │
│   │ • clientes      │  │ Vector DB       │  │ • Políticas     │            │
│   │ • empleados     │  │                 │  │ • Procedimientos│            │
│   │ • inventario    │  │ Para búsqueda   │  │                 │            │
│   │ • proveedores   │  │ semántica (RAG) │  │                 │            │
│   │ • recetas       │  │                 │  │                 │            │
│   │ • menu          │  │                 │  │                 │            │
│   │                 │  │                 │  │                 │            │
│   │ + Relaciones    │  │                 │  │                 │            │
│   │ + Tipos         │  │                 │  │                 │            │
│   │ + Descripciones │  │                 │  │                 │            │
│   └─────────────────┘  └─────────────────┘  └─────────────────┘            │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Tablas que Discovery Crea/Detecta por Vertical

```yaml
# config/verticals/restaurant.yaml

tables:
  core:
    - name: ventas
      description: "Transacciones de venta"
      common_columns: [fecha, hora, total, subtotal, iva, propina, metodo_pago]
      
    - name: clientes
      description: "Clientes (si hay programa de lealtad)"
      common_columns: [nombre, telefono, email, fecha_registro]
      
    - name: empleados
      description: "Personal del restaurante"
      common_columns: [nombre, puesto, fecha_ingreso, salario, turno]
      
    - name: inventario
      description: "Insumos y productos"
      common_columns: [nombre, categoria, cantidad, unidad, costo, minimo]
      
    - name: proveedores
      description: "Proveedores de insumos"
      common_columns: [nombre, contacto, telefono, terminos_pago]
      source: "Extraído de contratos + historial de compras"
      
    - name: menu
      description: "Productos del menú con precios"
      common_columns: [nombre, descripcion, precio, categoria, disponible]
      
    - name: recetas
      description: "Ingredientes por platillo"
      common_columns: [platillo, ingrediente, cantidad, unidad]
      source: "Extraído de documentos de recetas"
      
  optional:
    - name: mesas
      description: "Áreas y mesas del restaurante"
      
    - name: reservaciones
      description: "Reservas de clientes"
      
    - name: compras
      description: "Compras a proveedores"
      
    - name: gastos
      description: "Gastos fijos (renta, servicios)"
```

### Entity Extraction from Documents

```python
# analytics-engine/app/services/discovery/entity_extractor.py

class EntityExtractor:
    """Extrae entidades de documentos de texto."""
    
    ENTITY_TYPES = {
        'proveedor': {
            'keywords': ['proveedor', 'distribuidor', 'vendedor'],
            'fields': ['nombre', 'contacto', 'telefono', 'terminos_pago', 'descuento']
        },
        'receta': {
            'keywords': ['receta', 'preparación', 'ingredientes'],
            'fields': ['nombre', 'ingredientes', 'porciones', 'tiempo_preparacion']
        },
        'politica': {
            'keywords': ['política', 'regla', 'procedimiento'],
            'fields': ['titulo', 'descripcion', 'aplica_a']
        },
        'contrato': {
            'keywords': ['contrato', 'acuerdo', 'convenio'],
            'fields': ['partes', 'vigencia', 'terminos', 'obligaciones']
        }
    }
    
    async def extract_entities(
        self,
        text: str,
        source_file: str,
        vertical: str
    ) -> List[ExtractedEntity]:
        """
        Usa LLM para extraer entidades estructuradas de texto.
        """
        
        prompt = f"""
        Analiza este documento de un negocio tipo {vertical}.
        Extrae todas las entidades relevantes.
        
        DOCUMENTO:
        {text}
        
        TIPOS DE ENTIDADES A BUSCAR:
        - Proveedores (nombre, contacto, términos de pago)
        - Recetas/Productos (nombre, ingredientes, cantidades)
        - Políticas/Reglas (qué, cuándo, a quién aplica)
        - Personas/Contactos (nombre, rol, teléfono)
        - Términos comerciales (precios, descuentos, plazos)
        
        Responde en JSON:
        {{
            "entities": [
                {{
                    "type": "proveedor",
                    "data": {{
                        "nombre": "...",
                        "contacto": "...",
                        ...
                    }},
                    "confidence": 0.95,
                    "source_quote": "texto original..."
                }}
            ],
            "business_rules": [
                {{
                    "rule": "3 faltas = despido",
                    "category": "rrhh",
                    "source_quote": "..."
                }}
            ]
        }}
        """
        
        response = await self.llm.generate(prompt)
        return self._parse_extraction_response(response)
    
    async def create_tables_from_entities(
        self,
        entities: List[ExtractedEntity],
        existing_schema: SchemaRegistry
    ) -> List[TableDefinition]:
        """
        Crea o actualiza tablas basado en entidades extraídas.
        """
        
        tables_to_create = []
        
        for entity in entities:
            if entity.type == 'proveedor':
                # Crear/actualizar tabla proveedores
                if 'proveedores' not in existing_schema.tables:
                    tables_to_create.append(TableDefinition(
                        name='proveedores',
                        columns=[
                            Column('id', 'TEXT', primary_key=True),
                            Column('nombre', 'TEXT'),
                            Column('contacto', 'TEXT'),
                            Column('telefono', 'TEXT'),
                            Column('terminos_pago', 'TEXT'),
                            Column('descuento_pronto_pago', 'REAL'),
                        ],
                        source='Extraído de contratos'
                    ))
                
                # Agregar registro
                tables_to_create[-1].initial_data.append(entity.data)
            
            elif entity.type == 'receta':
                # Similar para recetas...
                pass
        
        return tables_to_create
```

### Relationship Finder

```python
# analytics-engine/app/services/discovery/relationship_finder.py

class RelationshipFinder:
    """Detecta relaciones entre tablas."""
    
    async def find_relationships(
        self,
        tables: Dict[str, DataFrame],
        schema: SchemaRegistry
    ) -> List[Relationship]:
        """
        Detecta foreign keys y relaciones semánticas.
        """
        
        relationships = []
        
        for table_name, df in tables.items():
            for column in df.columns:
                # 1. Buscar por nombre de columna
                if column.endswith('_id'):
                    target_table = column.replace('_id', '') + 's'
                    if target_table in tables:
                        relationships.append(Relationship(
                            from_table=table_name,
                            from_column=column,
                            to_table=target_table,
                            to_column='id',
                            confidence=0.9,
                            detected_by='naming_convention'
                        ))
                
                # 2. Buscar por coincidencia de valores
                for other_table, other_df in tables.items():
                    if other_table != table_name:
                        for other_col in other_df.columns:
                            overlap = self._calculate_value_overlap(
                                df[column], other_df[other_col]
                            )
                            if overlap > 0.8:
                                relationships.append(Relationship(
                                    from_table=table_name,
                                    from_column=column,
                                    to_table=other_table,
                                    to_column=other_col,
                                    confidence=overlap,
                                    detected_by='value_overlap'
                                ))
        
        # 3. Usar LLM para relaciones semánticas
        semantic_rels = await self._find_semantic_relationships(tables, schema)
        relationships.extend(semantic_rels)
        
        return relationships
    
    async def _find_semantic_relationships(
        self,
        tables: Dict[str, DataFrame],
        schema: SchemaRegistry
    ) -> List[Relationship]:
        """
        Usa LLM para encontrar relaciones no obvias.
        
        Ejemplo: recetas.ingrediente → inventario.producto
        (aunque los nombres no coincidan exactamente)
        """
        
        prompt = f"""
        Estas son las tablas de un negocio:
        
        {schema.to_summary()}
        
        Identifica relaciones semánticas entre columnas que podrían
        referirse a lo mismo aunque tengan nombres diferentes.
        
        Ejemplo: Si hay una tabla "recetas" con columna "ingrediente"
        y una tabla "inventario" con columna "producto", probablemente
        están relacionadas.
        
        Responde en JSON con las relaciones encontradas.
        """
        
        response = await self.llm.generate(prompt)
        return self._parse_relationships(response)
```

---

## 6. Onboarding System

### 6.1 Onboarding Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                     ONBOARDING FLOW                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  STEP 1: BASIC INFO                                             │
│  ┌────────────────────────────────────────────────────────┐     │
│  │ • Nombre del proyecto                                   │     │
│  │ • Tipo de negocio (selector visual)                    │     │
│  │ • Número de sucursales                                  │     │
│  │ • ¿Qué quieres poder preguntar? (multi-select)         │     │
│  └────────────────────────────────────────────────────────┘     │
│                          ↓                                       │
│  STEP 2: UPLOAD FILES                                           │
│  ┌────────────────────────────────────────────────────────┐     │
│  │ • Drag & drop archivos                                  │     │
│  │ • Análisis inicial (estructura, columnas)              │     │
│  │ • Detectar vertical si no fue seleccionado             │     │
│  └────────────────────────────────────────────────────────┘     │
│                          ↓                                       │
│  STEP 3: CONTEXTUAL QUESTIONS                                   │
│  ┌────────────────────────────────────────────────────────┐     │
│  │ • Preguntas específicas basadas en los datos           │     │
│  │ • "¿El Total incluye IVA?"                             │     │
│  │ • "¿Qué significa la columna 'Emp'?"                   │     │
│  │ • "¿Qué representan los valores A, B, C?"              │     │
│  │ • Opcional: "Saltar por ahora"                         │     │
│  └────────────────────────────────────────────────────────┘     │
│                          ↓                                       │
│  STEP 4: DISCOVERY & READY                                      │
│  ┌────────────────────────────────────────────────────────┐     │
│  │ • Procesar archivos con contexto                       │     │
│  │ • Crear Schema Registry                                 │     │
│  │ • Generar DuckDB                                        │     │
│  │ • ¡Listo para preguntar!                               │     │
│  └────────────────────────────────────────────────────────┘     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 6.2 Universal Questions (Step 1)

```typescript
// config/onboarding/universal.ts

export const UNIVERSAL_QUESTIONS = [
  {
    id: 'business_type',
    question: '¿Qué tipo de negocio tienes?',
    type: 'single-select',
    options: [
      { value: 'restaurant', label: 'Restaurante / Café / Bar', icon: '🍽️' },
      { value: 'retail', label: 'Tienda / Retail', icon: '🛒' },
      { value: 'beauty', label: 'Salón / Spa / Gym', icon: '💇' },
      { value: 'services', label: 'Servicios profesionales', icon: '🔧' },
      { value: 'other', label: 'Otro', icon: '📦', hasTextInput: true },
    ],
    required: true,
  },
  {
    id: 'location_count',
    question: '¿Cuántas sucursales o locales tienes?',
    type: 'single-select',
    options: [
      { value: '1', label: 'Solo 1' },
      { value: '2-5', label: '2 a 5' },
      { value: '6-20', label: '6 a 20' },
      { value: '20+', label: 'Más de 20' },
    ],
    required: true,
  },
  {
    id: 'interested_questions',
    question: '¿Qué te gustaría poder preguntarle a tus datos?',
    type: 'multi-select',
    options: [
      { value: 'sales', label: '¿Cuánto vendí hoy/esta semana/este mes?' },
      { value: 'top_products', label: '¿Cuáles son mis productos más vendidos?' },
      { value: 'compare_locations', label: '¿Cómo se comparan mis sucursales?' },
      { value: 'top_employees', label: '¿Qué empleado vende más?' },
      { value: 'inventory', label: '¿Qué debo resurtir de inventario?' },
      { value: 'top_customers', label: '¿Quiénes son mis mejores clientes?' },
      { value: 'other', label: 'Otro', hasTextInput: true },
    ],
    required: false,
  },
];
```

### 6.3 Contextual Questions Generator

```python
# analytics-engine/app/services/onboarding/questions.py

from typing import List
from app.models.business_context import ContextualQuestion

class ContextualQuestionGenerator:
    """Genera preguntas basadas en el análisis de los archivos subidos."""
    
    def generate_questions(
        self,
        columns: List[ColumnAnalysis],
        sample_values: dict,
        detected_vertical: str
    ) -> List[ContextualQuestion]:
        
        questions = []
        
        # 1. Preguntas sobre columnas de dinero
        money_columns = [c for c in columns if c.looks_like_money]
        for col in money_columns:
            questions.append(ContextualQuestion(
                id=f"iva_{col.name}",
                question=f"La columna '{col.original_name}' parece contener montos de dinero. ¿Los valores incluyen IVA?",
                type="single-select",
                options=[
                    {"value": "included", "label": "Sí, ya incluye IVA (16%)"},
                    {"value": "excluded", "label": "No, es antes de IVA"},
                    {"value": "no_iva", "label": "No aplica IVA a mi negocio"},
                ],
                applies_to=col.name,
                priority=1
            ))
        
        # 2. Preguntas sobre columnas con nombres crípticos
        cryptic_columns = [c for c in columns if len(c.name) <= 4 and not c.is_obvious]
        for col in cryptic_columns:
            sample = sample_values.get(col.name, [])[:5]
            questions.append(ContextualQuestion(
                id=f"meaning_{col.name}",
                question=f"Encontré una columna '{col.original_name}' con valores como: {', '.join(map(str, sample))}. ¿Qué representa?",
                type="single-select-other",
                options=self._suggest_meanings(col, detected_vertical),
                applies_to=col.name,
                priority=2
            ))
        
        # 3. Preguntas sobre valores especiales (ceros, nulos)
        for col in columns:
            if col.has_zeros and col.looks_like_money:
                questions.append(ContextualQuestion(
                    id=f"zeros_{col.name}",
                    question=f"Hay {col.zero_count} registros donde '{col.original_name}' = 0. ¿Qué significan?",
                    type="single-select",
                    options=[
                        {"value": "courtesy", "label": "Cortesías / No cobradas"},
                        {"value": "error", "label": "Errores (ignorar)"},
                        {"value": "cancel", "label": "Cancelaciones"},
                        {"value": "valid", "label": "Son válidos (sí hubo $0)"},
                    ],
                    applies_to=col.name,
                    priority=3
                ))
        
        # 4. Preguntas sobre códigos/categorías
        categorical_columns = [c for c in columns if c.is_categorical and c.unique_count <= 10]
        for col in categorical_columns:
            unique_values = sample_values.get(col.name, [])
            if len(unique_values) <= 6:
                questions.append(ContextualQuestion(
                    id=f"mapping_{col.name}",
                    question=f"La columna '{col.original_name}' tiene estos valores: {', '.join(map(str, unique_values))}. ¿Qué significa cada uno?",
                    type="value-mapping",
                    values_to_map=unique_values,
                    applies_to=col.name,
                    priority=2
                ))
        
        # Ordenar por prioridad y limitar a 7 preguntas máximo
        questions.sort(key=lambda q: q.priority)
        return questions[:7]
    
    def _suggest_meanings(self, col: ColumnAnalysis, vertical: str) -> List[dict]:
        """Sugiere significados basados en el vertical y patrones."""
        
        suggestions = []
        
        if vertical == "restaurant":
            if col.looks_like_id:
                suggestions = [
                    {"value": "employee_id", "label": "Número de empleado/mesero"},
                    {"value": "table_id", "label": "Número de mesa"},
                    {"value": "order_id", "label": "Número de orden/comanda"},
                ]
            elif col.looks_like_category:
                suggestions = [
                    {"value": "payment_type", "label": "Forma de pago"},
                    {"value": "order_type", "label": "Tipo de orden (local/para llevar)"},
                ]
        
        elif vertical == "retail":
            if col.looks_like_id:
                suggestions = [
                    {"value": "sku", "label": "Código de producto (SKU)"},
                    {"value": "employee_id", "label": "Número de empleado"},
                    {"value": "customer_id", "label": "Número de cliente"},
                ]
        
        elif vertical == "beauty":
            if col.looks_like_id:
                suggestions = [
                    {"value": "employee_id", "label": "Estilista/Empleado"},
                    {"value": "service_id", "label": "Tipo de servicio"},
                    {"value": "customer_id", "label": "Número de cliente"},
                ]
        
        # Siempre agregar "Otro"
        suggestions.append({"value": "other", "label": "Otro (especificar)", "hasTextInput": True})
        
        return suggestions
```

### 6.4 Business Context Model

```typescript
// packages/shared-types/src/business-context.ts

export interface BusinessContext {
  // From Step 1 (universal)
  businessType: 'restaurant' | 'retail' | 'beauty' | 'services' | 'other';
  businessTypeOther?: string;
  locationCount: '1' | '2-5' | '6-20' | '20+';
  interestedQuestions: string[];
  
  // From Step 3 (contextual)
  columnMappings: Record<string, ColumnContext>;
  businessRules: BusinessRule[];
  terminology: Record<string, string>;
  
  // Metadata
  completedAt?: string;
  skippedQuestions: string[];
}

export interface ColumnContext {
  originalName: string;
  mappedTo: string;
  description: string;
  userProvided: boolean;
  valueMapping?: Record<string, string>;
}

export interface BusinessRule {
  rule: string;
  source: 'user' | 'inferred';
  confidence: number;
  appliesTo: string[];
}
```

---

## 7. Vertical Knowledge System

### 7.1 Vertical Detection

```python
# analytics-engine/app/services/discovery/vertical.py

from typing import Tuple
import re

class VerticalDetector:
    """Detecta el tipo de negocio basado en columnas y valores."""
    
    # Signatures por vertical
    VERTICAL_SIGNATURES = {
        "restaurant": {
            "column_patterns": [
                r"mesa", r"mesero", r"propina", r"tip", r"comanda",
                r"platillo", r"bebida", r"cubierto", r"comensal"
            ],
            "value_patterns": [
                r"efectivo|tarjeta|transferencia",  # Formas de pago
                r"entrada|plato fuerte|postre|bebida",  # Categorías
                r"para llevar|local|delivery",  # Tipos de orden
            ],
            "required_matches": 2
        },
        "retail": {
            "column_patterns": [
                r"sku", r"codigo", r"inventario", r"stock", r"existencia",
                r"proveedor", r"almacen", r"sucursal"
            ],
            "value_patterns": [
                r"pieza|unidad|caja|par",  # Unidades
            ],
            "required_matches": 2
        },
        "beauty": {
            "column_patterns": [
                r"cita", r"appointment", r"servicio", r"duracion",
                r"estilista", r"tratamiento", r"membresia"
            ],
            "value_patterns": [
                r"corte|tinte|manicure|pedicure|facial|masaje",
            ],
            "required_matches": 2
        },
        "services": {
            "column_patterns": [
                r"factura", r"cfdi", r"cliente", r"cotizacion",
                r"proyecto", r"hora", r"consulta"
            ],
            "value_patterns": [
                r"pagado|pendiente|cancelado",  # Status
            ],
            "required_matches": 2
        }
    }
    
    def detect(
        self,
        columns: List[str],
        sample_values: Dict[str, List[str]]
    ) -> Tuple[str, float]:
        """
        Detecta el vertical y retorna (vertical, confidence).
        """
        scores = {}
        
        for vertical, signature in self.VERTICAL_SIGNATURES.items():
            score = 0
            
            # Match column patterns
            for col in columns:
                col_lower = col.lower()
                for pattern in signature["column_patterns"]:
                    if re.search(pattern, col_lower):
                        score += 1
                        break
            
            # Match value patterns
            all_values = " ".join(
                str(v).lower() 
                for values in sample_values.values() 
                for v in values[:10]
            )
            for pattern in signature["value_patterns"]:
                if re.search(pattern, all_values):
                    score += 1
            
            scores[vertical] = score
        
        # Get best match
        best_vertical = max(scores, key=scores.get)
        best_score = scores[best_vertical]
        
        required = self.VERTICAL_SIGNATURES[best_vertical]["required_matches"]
        
        if best_score >= required:
            confidence = min(best_score / (required * 2), 1.0)
            return (best_vertical, confidence)
        
        return ("general", 0.5)
```

### 7.2 Vertical Knowledge Config

```yaml
# config/verticals/restaurant.yaml

vertical: restaurant
display_name: "Restaurante / Café / Bar"
icon: "🍽️"

# Tablas típicas
common_tables:
  - name: ventas
    description: "Transacciones de venta"
    typical_columns:
      - name: fecha
        aliases: ["date", "fch", "dia"]
        type: DATE
      - name: monto_total
        aliases: ["total", "importe", "imp", "amount"]
        type: REAL
        is_money: true
      - name: propina
        aliases: ["tip", "propina"]
        type: REAL
        is_money: true
        nullable: true
      - name: mesero_id
        aliases: ["mesero", "emp", "empleado", "waiter"]
        type: INTEGER
        is_foreign_key: true
      - name: forma_pago
        aliases: ["pago", "payment", "tipo_pago"]
        type: TEXT
        is_categorical: true

  - name: productos
    description: "Catálogo de productos/platillos"
    typical_columns:
      - name: nombre
        type: TEXT
      - name: categoria
        type: TEXT
        is_categorical: true
      - name: precio
        type: REAL
        is_money: true
      - name: costo
        type: REAL
        is_money: true
        nullable: true

# Reglas de negocio
business_rules:
  - "IVA generalmente incluido (16%)"
  - "Propinas no son parte del ingreso del restaurante"
  - "Ticket promedio es un KPI clave"
  - "Rotación de mesas importa en horarios pico"

# KPIs típicos
kpis:
  - name: "Ticket Promedio"
    formula: "AVG(monto_total)"
    unit: "MXN"
  - name: "Ventas del Día"
    formula: "SUM(monto_total) WHERE fecha = TODAY"
    unit: "MXN"
  - name: "Ventas por Mesero"
    formula: "SUM(monto_total) GROUP BY mesero_id"
    unit: "MXN"
  - name: "Propina Promedio"
    formula: "AVG(propina) WHERE propina > 0"
    unit: "MXN"

# Queries comunes
common_queries:
  - intent: "ventas_hoy"
    patterns: ["cuánto vendí hoy", "ventas de hoy", "qué vendimos hoy"]
    sql_template: "SELECT SUM(monto_total) FROM ventas WHERE fecha = CURRENT_DATE"
  - intent: "ventas_mes"
    patterns: ["ventas del mes", "cuánto llevo este mes", "ventas mensuales"]
    sql_template: "SELECT SUM(monto_total) FROM ventas WHERE strftime('%Y-%m', fecha) = strftime('%Y-%m', 'now')"
  - intent: "ticket_promedio"
    patterns: ["ticket promedio", "cuenta promedio", "promedio por cliente"]
    sql_template: "SELECT AVG(monto_total) FROM ventas"
  - intent: "top_mesero"
    patterns: ["mejor mesero", "quién vende más", "mesero que más vende"]
    sql_template: "SELECT mesero_id, SUM(monto_total) as total FROM ventas GROUP BY mesero_id ORDER BY total DESC LIMIT 1"
  - intent: "formas_pago"
    patterns: ["cómo pagan", "formas de pago", "efectivo vs tarjeta"]
    sql_template: "SELECT forma_pago, SUM(monto_total), COUNT(*) FROM ventas GROUP BY forma_pago"

# Terminología local
terminology:
  cuenta: ["ticket", "nota", "comanda"]
  mesero: ["waiter", "empleado", "server", "mozo"]
  propina: ["tip", "servicio"]
  platillo: ["dish", "producto", "item"]
  efectivo: ["cash", "contado"]
```

```yaml
# config/verticals/retail.yaml

vertical: retail
display_name: "Tienda / Retail"
icon: "🛒"

common_tables:
  - name: ventas
    description: "Transacciones de venta"
    typical_columns:
      - name: fecha
        aliases: ["date", "fch"]
        type: DATE
      - name: producto
        aliases: ["item", "articulo", "sku"]
        type: TEXT
      - name: cantidad
        aliases: ["qty", "cant", "units"]
        type: INTEGER
      - name: precio_unitario
        aliases: ["precio", "price", "pu"]
        type: REAL
        is_money: true
      - name: total
        aliases: ["importe", "monto"]
        type: REAL
        is_money: true

  - name: inventario
    description: "Stock de productos"
    typical_columns:
      - name: producto
        aliases: ["sku", "codigo", "item"]
        type: TEXT
      - name: existencia
        aliases: ["stock", "cantidad", "disponible"]
        type: INTEGER
      - name: minimo
        aliases: ["min", "reorden", "punto_reorden"]
        type: INTEGER
      - name: costo
        type: REAL
        is_money: true

business_rules:
  - "Margen = (Precio - Costo) / Precio"
  - "Rotación de inventario es crítica"
  - "Productos bajo mínimo necesitan resurtirse"
  - "80/20: 20% de productos generan 80% de ventas"

kpis:
  - name: "Margen Bruto"
    formula: "(SUM(total) - SUM(costo)) / SUM(total) * 100"
    unit: "%"
  - name: "Productos a Resurtir"
    formula: "COUNT(*) WHERE existencia < minimo"
    unit: "productos"
  - name: "Ventas del Día"
    formula: "SUM(total) WHERE fecha = TODAY"
    unit: "MXN"

common_queries:
  - intent: "productos_resurtir"
    patterns: ["qué debo resurtir", "productos bajos", "falta de stock"]
    sql_template: "SELECT producto, existencia, minimo FROM inventario WHERE existencia < minimo"
  - intent: "top_productos"
    patterns: ["productos más vendidos", "qué se vende más", "top productos"]
    sql_template: "SELECT producto, SUM(cantidad) as vendido FROM ventas GROUP BY producto ORDER BY vendido DESC LIMIT 10"

terminology:
  sku: ["código", "clave", "artículo"]
  existencia: ["stock", "inventario", "disponible"]
  proveedor: ["vendor", "supplier", "distribuidor"]
```

---

## 8. Schema Registry Structure

### 8.1 TypeScript Interface

```typescript
// packages/shared-types/src/schema-registry.ts

export interface SchemaRegistry {
  version: number;
  projectId: string;
  
  // Vertical
  vertical: 'restaurant' | 'retail' | 'beauty' | 'services' | 'general';
  verticalConfidence: number;
  
  generatedAt: string;
  
  // Database metadata
  database: {
    tables: Record<string, TableDefinition>;
    relationships: Relationship[];
  };
  
  // Business context (merged from user onboarding + inferred)
  business: {
    rules: BusinessRule[];
    terminology: Record<string, string>;
    dateFormats: string[];
    currency: string;
    timezone: string;
  };
  
  // Query optimization
  queryHints: {
    commonQueries: Record<string, string>;
    aggregationColumns: string[];
    dateColumns: string[];
    categoryColumns: string[];
    moneyColumns: string[];
  };
  
  // Source tracking
  sources: DataSourceSummary[];
}

export interface TableDefinition {
  name: string;
  description: string;
  originalSource: string;
  rowCount: number;
  columns: Record<string, ColumnDefinition>;
}

export interface ColumnDefinition {
  name: string;
  type: 'INTEGER' | 'REAL' | 'TEXT' | 'DATE' | 'DATETIME' | 'BOOLEAN';
  description: string;
  originalNames: string[];
  nullable: boolean;
  isPrimaryKey: boolean;
  isForeignKey: boolean;
  foreignKeyRef?: string;
  isMoney: boolean;
  isCategory: boolean;
  sampleValues: string[];
  statistics?: ColumnStatistics;
  
  // User-provided context
  userContext?: {
    source: 'onboarding' | 'feedback';
    question?: string;
    answer?: string;
  };
}

export interface ColumnStatistics {
  min?: number;
  max?: number;
  avg?: number;
  distinctCount?: number;
  nullCount?: number;
  zeroCount?: number;
}

export interface Relationship {
  fromTable: string;
  fromColumn: string;
  toTable: string;
  toColumn: string;
  type: 'one-to-one' | 'one-to-many' | 'many-to-many';
}

export interface BusinessRule {
  rule: string;
  source: 'user' | 'inferred' | 'vertical_default';
  confidence: number;
  appliesTo: string[];
}

export interface DataSourceSummary {
  id: string;
  filename: string;
  uploadedAt: string;
  rowCount: number;
  tables: string[];
}
```

---

## 9. Model Abstraction Layer

### 9.1 Configuration File

```yaml
# config/models.yaml

# Default models by query tier
text_to_sql:
  tiers:
    simple:
      primary: "gpt-5-mini"
      fallback: "gemini-3-flash"
      max_tokens: 1000
      temperature: 0.1
      description: "Aggregaciones simples, filtros básicos"
    complex:
      primary: "gemini-3-flash"
      fallback: "claude-sonnet-4-5-20250514"
      max_tokens: 2000
      temperature: 0.2
      description: "JOINs múltiples, subqueries, window functions"
    analytical:
      primary: "gpt-5.1"
      fallback: "gpt-5"
      max_tokens: 4000
      temperature: 0.3
      description: "Análisis estadístico, Python fallback"

discovery:
  structure_detection: "gpt-5-mini"
  schema_inference: "gpt-5-mini"
  semantic_analysis: "gpt-5-mini"
  vertical_detection: "gemini-3-flash"
  question_generation: "gpt-5-mini"

# Overrides by CLIENT tier (pricing tier, not query tier)
client_tier_overrides:
  starter:
    text_to_sql:
      simple:
        primary: "gpt-5-mini"  # Cheapest
  professional:
    text_to_sql:
      simple:
        primary: "gemini-3-flash"  # Better accuracy
  enterprise:
    text_to_sql:
      simple:
        primary: "gemini-3-flash"
      complex:
        primary: "claude-sonnet-4-5-20250514"

# Cost tracking (per 1M tokens)
model_costs:
  gpt-5-mini:
    input: 0.25
    output: 2.00
  gpt-5:
    input: 1.25
    output: 10.00
  gemini-3-flash:
    input: 0.50
    output: 3.00
  claude-sonnet-4-5-20250514:
    input: 3.00
    output: 15.00

# A/B Experiments
experiments:
  - name: "test_gpt6_nano"
    enabled: false
    model: "gpt-6-nano"
    traffic_percentage: 5
    target_tiers: ["starter", "professional"]
    target_query_types: ["simple"]
    metrics:
      - accuracy
      - latency_ms
      - cost_usd
```

### 9.2 Model Router Implementation

```typescript
// packages/llm-client/src/router.ts

import { load } from 'js-yaml';
import { readFileSync } from 'fs';

interface ModelConfig {
  primary: string;
  fallback: string;
  maxTokens: number;
  temperature: number;
}

interface ModelSelection {
  model: string;
  reason: 'primary' | 'fallback' | 'experiment';
  experiment?: string;
  config: ModelConfig;
}

export class ModelRouter {
  private config: any;
  
  constructor() {
    this.config = load(readFileSync('config/models.yaml', 'utf-8'));
  }
  
  async selectModel(request: {
    queryType: 'simple' | 'complex' | 'analytical';
    clientTier: 'starter' | 'professional' | 'business' | 'enterprise';
    projectId: string;
  }): Promise<ModelSelection> {
    const { queryType, clientTier, projectId } = request;
    
    // 1. Get base config for query type
    let modelConfig = this.config.text_to_sql.tiers[queryType];
    
    // 2. Apply client tier overrides if exists
    const tierOverride = this.config.client_tier_overrides?.[clientTier]?.text_to_sql?.[queryType];
    if (tierOverride) {
      modelConfig = { ...modelConfig, ...tierOverride };
    }
    
    // 3. Check for active experiments
    const experiment = this.checkExperiment(request);
    if (experiment) {
      return {
        model: experiment.model,
        reason: 'experiment',
        experiment: experiment.name,
        config: { ...modelConfig, primary: experiment.model }
      };
    }
    
    // 4. Check availability of primary model
    const available = await this.checkAvailability(modelConfig.primary);
    
    return {
      model: available ? modelConfig.primary : modelConfig.fallback,
      reason: available ? 'primary' : 'fallback',
      config: modelConfig
    };
  }
  
  private checkExperiment(request: any): { name: string; model: string } | null {
    for (const exp of this.config.experiments || []) {
      if (!exp.enabled) continue;
      if (!exp.target_tiers.includes(request.clientTier)) continue;
      if (!exp.target_query_types.includes(request.queryType)) continue;
      
      // Simple hash-based assignment
      const hash = this.hashCode(request.projectId + exp.name);
      const bucket = Math.abs(hash) % 100;
      
      if (bucket < exp.traffic_percentage) {
        return { name: exp.name, model: exp.model };
      }
    }
    return null;
  }
  
  private async checkAvailability(model: string): Promise<boolean> {
    // In production, check rate limits and health
    return true;
  }
  
  private hashCode(str: string): number {
    let hash = 0;
    for (let i = 0; i < str.length; i++) {
      hash = ((hash << 5) - hash) + str.charCodeAt(i);
      hash |= 0;
    }
    return hash;
  }
}
```

### 9.3 Cost Tracker

```typescript
// packages/llm-client/src/tracker.ts

interface QueryMetrics {
  model: string;
  tier: string;
  inputTokens: number;
  outputTokens: number;
  latencyMs: number;
  success: boolean;
  projectId: string;
  queryId: string;
}

export class CostTracker {
  private modelCosts: Record<string, { input: number; output: number }>;
  
  calculateCost(metrics: QueryMetrics): number {
    const costs = this.modelCosts[metrics.model];
    if (!costs) return 0;
    
    const inputCost = (metrics.inputTokens / 1_000_000) * costs.input;
    const outputCost = (metrics.outputTokens / 1_000_000) * costs.output;
    
    return inputCost + outputCost;
  }
  
  async track(metrics: QueryMetrics): Promise<void> {
    const cost = this.calculateCost(metrics);
    
    // Store in database for analytics
    await db.insert(queries).values({
      id: metrics.queryId,
      projectId: metrics.projectId,
      modelUsed: metrics.model,
      modelTier: metrics.tier,
      inputTokens: metrics.inputTokens,
      outputTokens: metrics.outputTokens,
      costUsd: cost,
      executionTimeMs: metrics.latencyMs,
    });
  }
}
```

---

## 10. Re-Upload & Incremental Data Pipeline

### 10.1 Incremental Ingestion Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                      INCREMENTAL INGESTION PIPELINE                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  1. UPLOAD                                                                  │
│     └── Usuario sube nuevo archivo                                          │
│                                                                              │
│  2. FINGERPRINT                                                             │
│     ├── Hash del archivo (detectar duplicados exactos)                     │
│     ├── Análisis de estructura (columnas, tipos)                           │
│     └── Detectar rango de fechas                                            │
│                                                                              │
│  3. MATCH                                                                   │
│     └── Comparar con tablas existentes en Schema Registry                  │
│         ├── Match score > 90% → Auto-clasificar                            │
│         └── Match score < 90% → Preguntar al usuario                       │
│                                                                              │
│  4. CLASSIFY (auto o usuario)                                              │
│     ├── APPEND: Agregar a tabla existente                                  │
│     ├── REPLACE: Reemplazar rango de fechas                                │
│     ├── NEW_TABLE: Crear tabla nueva                                       │
│     └── SKIP: Duplicado exacto, ignorar                                    │
│                                                                              │
│  5. EXECUTE                                                                 │
│     ├── APPEND: INSERT con deduplicación                                   │
│     ├── REPLACE: DELETE rango + INSERT                                     │
│     └── NEW_TABLE: Full discovery pipeline                                 │
│                                                                              │
│  6. UPDATE                                                                  │
│     ├── Actualizar Schema Registry (stats, rowCount)                       │
│     ├── Registrar en data_sources                                          │
│     └── Recalcular tier de infraestructura si necesario                    │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 10.2 Incremental Ingestion Service

```python
# analytics-engine/app/services/ingestion/incremental.py

from typing import Literal, Optional
from dataclasses import dataclass
import hashlib

@dataclass
class IngestionResult:
    status: Literal['processed', 'skipped', 'needs_confirmation', 'error']
    action: Optional[Literal['append', 'replace', 'new_table']] = None
    table: Optional[str] = None
    rows_affected: int = 0
    message: Optional[str] = None
    options: Optional[list] = None  # For needs_confirmation

class IncrementalIngestion:
    
    def __init__(self, project_id: str):
        self.project_id = project_id
        self.schema_registry = self._load_schema_registry()
    
    async def process_file(self, file_path: str, filename: str) -> IngestionResult:
        # 1. Compute file hash
        file_hash = self._compute_hash(file_path)
        
        # 2. Check for exact duplicate
        if await self._is_duplicate(file_hash):
            return IngestionResult(
                status='skipped',
                message=f"El archivo '{filename}' ya fue subido anteriormente."
            )
        
        # 3. Analyze structure
        structure = await self._analyze_structure(file_path)
        
        # 4. Find matching tables
        matches = self._find_matches(structure)
        
        if len(matches) == 0:
            # No match - needs new table
            return await self._create_new_table(file_path, filename, structure)
        
        if len(matches) == 1 and matches[0].confidence > 0.9:
            # Clear match - auto append
            return await self._append_to_table(
                file_path, filename, matches[0].table, structure
            )
        
        # Ambiguous - ask user
        return IngestionResult(
            status='needs_confirmation',
            message=f"Encontré datos similares a tablas existentes.",
            options=[
                {
                    'action': 'append',
                    'table': m.table,
                    'confidence': m.confidence,
                    'description': f"Agregar a '{m.table}' ({m.confidence:.0%} similar)"
                }
                for m in matches
            ] + [{
                'action': 'new_table',
                'table': structure.suggested_name,
                'description': f"Crear nueva tabla '{structure.suggested_name}'"
            }]
        )
    
    async def _append_to_table(
        self,
        file_path: str,
        filename: str,
        table: str,
        structure: FileStructure
    ) -> IngestionResult:
        # Check for date overlap
        date_range = structure.date_range
        existing_range = await self._get_table_date_range(table)
        
        if self._ranges_overlap(date_range, existing_range):
            # Use upsert with deduplication
            rows = await self._upsert_with_dedup(file_path, table, date_range)
            action = 'replace'
        else:
            # Simple append
            rows = await self._simple_append(file_path, table)
            action = 'append'
        
        # Update schema registry
        await self._update_registry(table, rows)
        
        # Record data source
        await self._record_source(filename, table, action, rows)
        
        return IngestionResult(
            status='processed',
            action=action,
            table=table,
            rows_affected=rows,
            message=f"Se agregaron {rows} registros a '{table}'."
        )
    
    async def _upsert_with_dedup(
        self,
        file_path: str,
        table: str,
        date_range: tuple
    ) -> int:
        """Replace data in date range, then insert new data."""
        
        start_date, end_date = date_range
        
        # Get date column from schema
        date_col = self._get_date_column(table)
        
        # Delete existing data in range
        delete_sql = f"""
            DELETE FROM {table} 
            WHERE {date_col} BETWEEN '{start_date}' AND '{end_date}'
        """
        await self._execute(delete_sql)
        
        # Insert new data
        return await self._simple_append(file_path, table)
    
    def _compute_hash(self, file_path: str) -> str:
        """Compute SHA256 hash of file."""
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
        return sha256.hexdigest()
```

---

## 11. API Contracts

### 11.1 API Gateway Endpoints

Base URL: `https://api.iavoqado.com/v1`

#### Authentication

```typescript
// POST /auth/register
Request: { email: string; password: string; name?: string; }
Response: { user: User; token: string; }

// POST /auth/login
Request: { email: string; password: string; }
Response: { user: User; token: string; }
```

#### Projects & Onboarding

```typescript
// POST /projects
// Step 1: Create project with basic info
Request: {
  name: string;
  businessType: 'restaurant' | 'retail' | 'beauty' | 'services' | 'other';
  businessTypeOther?: string;
  locationCount: '1' | '2-5' | '6-20' | '20+';
  interestedQuestions?: string[];
}
Response: { project: Project; }

// POST /projects/:id/upload
// Step 2: Upload files
Content-Type: multipart/form-data
Request: { files: File[]; }
Response: {
  dataSources: DataSource[];
  analysisComplete: boolean;
  contextualQuestions?: ContextualQuestion[];  // If analysis complete
}

// POST /projects/:id/onboarding/context
// Step 3: Answer contextual questions
Request: {
  answers: Array<{
    questionId: string;
    value: string | Record<string, string>;  // string for single-select, object for mappings
  }>;
  skipped?: string[];  // Question IDs that were skipped
}
Response: {
  status: 'processing' | 'ready';
  message: string;
}

// GET /projects/:id/onboarding/status
Response: {
  step: 'basic' | 'upload' | 'context' | 'processing' | 'complete';
  progress?: number;  // 0-100 if processing
  canSkip: boolean;
}
```

#### Upload (Incremental)

```typescript
// POST /projects/:id/upload
// For re-uploads after initial setup
Content-Type: multipart/form-data
Request: { file: File; }
Response: {
  dataSource: DataSource;
  status: 'processed' | 'needs_confirmation';
  action?: 'append' | 'replace' | 'new_table';
  options?: UploadOption[];  // If needs_confirmation
  message: string;
}

// POST /projects/:id/upload/:sourceId/confirm
// Confirm action for ambiguous uploads
Request: {
  action: 'append' | 'replace' | 'new_table';
  targetTable?: string;
}
Response: {
  status: 'processed';
  rowsAffected: number;
  message: string;
}
```

#### Database Connections

```typescript
// POST /projects/:id/connections
// Add a new database connection
Request: {
  name: string;
  driver: 'mysql' | 'postgresql' | 'sqlserver' | 'bigquery' | 'snowflake';
  host: string;
  port: number;
  database: string;
  username: string;
  password: string;  // Will be encrypted and stored in secrets manager
  schema?: string;   // For PostgreSQL/Snowflake
  ssl?: {
    enabled: boolean;
    ca?: string;     // CA certificate content
  };
  sshTunnel?: {
    enabled: boolean;
    host: string;
    port: number;
    username: string;
    privateKey: string;
  };
}
Response: {
  connection: DbConnection;
  status: 'testing' | 'connected' | 'error';
  message: string;
}

// POST /projects/:id/connections/:connId/test
// Test connection without saving
Response: {
  success: boolean;
  latencyMs: number;
  serverVersion: string;
  message: string;
}

// POST /projects/:id/connections/:connId/introspect
// Run full introspection on connected database
Response: {
  status: 'introspecting' | 'complete' | 'error';
  progress?: number;  // 0-100
  result?: {
    tables: TableInfo[];
    relationships: Relationship[];
    triggers: TriggerInfo[];
    storedProcedures: ProcedureInfo[];
  };
  contextualQuestions?: ContextualQuestion[];  // Generated from introspection
}

// GET /projects/:id/connections
// List all connections for a project
Response: {
  connections: DbConnection[];
}

// GET /projects/:id/connections/:connId
// Get connection details (without password)
Response: {
  connection: DbConnection;
  introspectionResult?: IntrospectionResult;
}

// DELETE /projects/:id/connections/:connId
// Remove a connection
Response: {
  success: boolean;
}

// POST /projects/:id/connections/:connId/refresh
// Re-introspect to detect schema changes
Response: {
  changes: SchemaChange[];  // Added/removed tables, columns
  requiresReview: boolean;
}
```

#### Integrations (POS/ERP)

```typescript
// GET /integrations/available
// List available integrations
Response: {
  integrations: Array<{
    type: string;  // 'softrestaurant', 'aspel', 'shopify'
    name: string;
    description: string;
    authType: 'api_key' | 'oauth' | 'credentials';
    requiredFields: string[];
  }>;
}

// POST /projects/:id/integrations
// Connect an integration
Request: {
  type: 'softrestaurant' | 'aspel' | 'shopify' | 'woocommerce';
  credentials: Record<string, string>;  // Depends on integration type
  syncFrequency: 'realtime' | 'hourly' | 'daily' | 'manual';
}
Response: {
  integration: Integration;
  status: 'connecting' | 'syncing' | 'ready' | 'error';
}

// POST /projects/:id/integrations/:intId/sync
// Trigger manual sync
Response: {
  status: 'syncing';
  estimatedTime: number;  // seconds
}
```

#### Queries

```typescript
// POST /projects/:id/query
Request: { question: string; }
Response: {
  query: {
    id: string;
    question: string;
    sql: string;
    model: string;
    confidence: number;
    result: {
      columns: string[];
      rows: any[][];
      rowCount: number;
    };
    executionTimeMs: number;
    interpretation: string;
  };
}

// POST /projects/:id/query/:queryId/feedback
Request: { isCorrect: boolean; comment?: string; }
Response: { success: true; }
```

---

## 12. LLM Prompts

### 12.1 Text-to-SQL Prompt

```python
TEXT_TO_SQL_PROMPT = """Eres un experto en SQL que ayuda a usuarios mexicanos a consultar sus datos de negocio.

## CONTEXTO DEL NEGOCIO
Tipo de negocio: {vertical}
{business_rules}

## SCHEMA DE BASE DE DATOS
{schema_description}

## TABLAS DISPONIBLES
{tables_list}

## RELACIONES
{relationships}

## TERMINOLOGÍA
{terminology}

## QUERIES COMUNES DE REFERENCIA
{common_queries}

## PREGUNTA DEL USUARIO
{question}

## INSTRUCCIONES
1. Genera SQL válido para DuckDB/SQLite
2. Usa los nombres de columna EXACTOS del schema
3. Para fechas, usa funciones de DuckDB (strftime, date_trunc)
4. Si la pregunta es ambigua, haz la interpretación más razonable
5. Incluye alias descriptivos en los resultados
6. Limita a 1000 filas máximo
7. Si hay reglas de negocio relevantes (ej: IVA incluido), aplícalas

## RESPUESTA
Responde SOLO con JSON válido:
{{
  "sql": "SELECT ...",
  "interpretation": "Explicación en español de qué hace el query",
  "confidence": 0.0-1.0,
  "assumptions": ["suposiciones si la pregunta era ambigua"],
  "appliedRules": ["reglas de negocio aplicadas"]
}}
"""
```

### 12.2 Vertical Detection Prompt

```python
VERTICAL_DETECTION_PROMPT = """Analiza estos datos y determina el tipo de negocio.

## COLUMNAS DETECTADAS
{columns}

## MUESTRA DE VALORES
{sample_values}

## TIPOS DE NEGOCIO POSIBLES
- restaurant: Restaurante, café, bar, taquería, fonda
- retail: Tienda de ropa, ferretería, abarrotes, tienda en general
- beauty: Salón de belleza, spa, barbería, gimnasio
- services: Consultorios, despachos, talleres, servicios profesionales
- general: No se puede determinar claramente

## INSTRUCCIONES
Analiza las columnas y valores para determinar el tipo de negocio.
Busca patrones como:
- restaurant: mesa, mesero, propina, platillo
- retail: sku, inventario, producto, proveedor
- beauty: cita, servicio, estilista, membresía
- services: factura, cliente, cotización, proyecto

Responde SOLO con JSON:
{{
  "vertical": "restaurant|retail|beauty|services|general",
  "confidence": 0.0-1.0,
  "reasoning": "Explicación breve de por qué detectaste este vertical",
  "signals": ["señales que encontraste en los datos"]
}}
"""
```

### 12.3 Contextual Questions Prompt

```python
CONTEXTUAL_QUESTIONS_PROMPT = """Genera preguntas para aclarar el significado de datos ambiguos.

## CONTEXTO
Tipo de negocio: {vertical}

## COLUMNA A ANALIZAR
Nombre: {column_name}
Tipo detectado: {column_type}
Valores de muestra: {sample_values}
Estadísticas: {statistics}

## INSTRUCCIONES
Genera una pregunta clara y concisa en español para que el usuario aclare qué representa esta columna o sus valores.

La pregunta debe:
1. Ser fácil de entender para alguien no técnico
2. Ofrecer opciones predefinidas cuando sea posible
3. Incluir los valores de muestra para dar contexto

Responde con JSON:
{{
  "question": "La pregunta en español",
  "type": "single-select|multi-select|text|value-mapping",
  "options": [
    {{"value": "valor_interno", "label": "Texto visible"}}
  ],
  "priority": 1-3,
  "reason": "Por qué es importante aclarar esto"
}}
"""
```

---

## 13. Implementation Phases

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         ROADMAP DE IMPLEMENTACIÓN                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   FASE 1: ARCHIVOS (MVP)                    Semanas 1-8 (50 días)           │
│   ═══════════════════════                                                   │
│   Todo lo necesario para que un usuario suba Excel y pregunte.              │
│   Target: 10 beta users con archivos.                                       │
│                                                                              │
│   ─────────────────────────────────────────────────────────────────────     │
│                                                                              │
│   FASE 2A: BD EN LA NUBE                    Semanas 9-12 (20 días)          │
│   ══════════════════════                                                    │
│   Conexión directa a MySQL/PostgreSQL en la nube.                           │
│   Solo requiere URL de conexión.                                            │
│   Target: Clientes con BD en Railway/AWS/Supabase.                         │
│                                                                              │
│   ─────────────────────────────────────────────────────────────────────     │
│                                                                              │
│   FASE 2B: BD LOCALES (AGENT)               Semanas 13-20 (40 días)         │
│   ═══════════════════════════                                               │
│   IAvoqado Agent para SoftRestaurant, Aspel, etc.                          │
│   Conexión via WebSocket.                                                   │
│   Target: Restaurantes con SoftRestaurant.                                  │
│                                                                              │
│   ─────────────────────────────────────────────────────────────────────     │
│                                                                              │
│   FASE 3: INTEGRACIONES                     Post-lanzamiento                │
│   ═════════════════════                                                     │
│   Shopify, WooCommerce, APIs.                                               │
│   OAuth + Sync.                                                             │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## FASE 1: Archivos (MVP) - 50 días

### 1.1 Project Setup (Días 1-3)

**Objetivo**: Monorepo funcionando con todos los servicios corriendo

```bash
# Setup
mkdir iavoqado && cd iavoqado
pnpm init
pnpm add -D turbo typescript

# Create structure
mkdir -p apps/{api-gateway,analytics-engine,web}
mkdir -p packages/{shared-types,database,llm-client}
mkdir -p config/verticals
```

**Deliverables**:
- [ ] Monorepo structure working
- [ ] `pnpm dev` starts all services
- [ ] Docker compose for local development
- [ ] TypeScript configs set up
- [ ] `.env.example` with all variables

### 1.2 Database & Auth (Días 4-6)

**Objetivo**: Auth funcionando, database schemas creados

**Deliverables**:
- [ ] Turso database created
- [ ] Drizzle schema with all tables
- [ ] Migrations running
- [ ] Better Auth configured
- [ ] Protected routes working

### 1.3 Onboarding Flow - Part 1 (Días 7-10)

**Objetivo**: Usuario puede crear proyecto y responder preguntas universales

**Deliverables**:
- [ ] Create project endpoint
- [ ] Universal questions config
- [ ] Onboarding UI (steps 1-2)
- [ ] Business context storage

### 1.4 File Upload & Analysis (Días 11-15)

**Objetivo**: Upload de archivos funcionando con análisis básico

**Deliverables**:
- [ ] File upload to R2
- [ ] Excel/CSV parsing with pandas
- [ ] Structure detection
- [ ] Column analysis
- [ ] Vertical detection
- [ ] Contextual questions generation

### 1.5 Onboarding Flow - Part 2 (Días 16-18)

**Objetivo**: Usuario puede responder preguntas contextuales

**Deliverables**:
- [ ] Contextual questions UI
- [ ] Answer processing
- [ ] Business context merging
- [ ] Skip flow

### 1.6 Discovery Engine (Días 19-26)

**Objetivo**: Full discovery pipeline funcionando para ARCHIVOS

**Deliverables**:
- [ ] Document Discovery (parse files)
- [ ] Schema Inference
- [ ] Semantic Discovery
- [ ] Business Logic extraction
- [ ] DuckDB creation
- [ ] Schema Registry generation
- [ ] Vertical knowledge integration

### 1.7 Text-to-SQL Engine (Días 27-33)

**Objetivo**: Queries funcionando con buena accuracy

**Deliverables**:
- [ ] Model router
- [ ] SQL generator with vertical context
- [ ] 5-layer validation
- [ ] Confidence scoring
- [ ] Query executor (DuckDB)
- [ ] Result formatting

### 1.8 Chat Interface (Días 34-38) ✅

**Objetivo**: UI de chat completa

**Deliverables**:
- [x] Chat interface
- [x] Message bubbles
- [x] Query input
- [x] Result display (tables, charts)
- [x] Confidence indicator (question_type badge)
- [x] Feedback buttons

### 1.9 Re-upload & Incremental (Días 39-42) ✅

**Objetivo**: Re-upload funcionando

**Deliverables**:
- [x] File fingerprinting (SHA256 hash + structure hash)
- [x] Match detection (Jaccard similarity for columns)
- [x] Append/replace logic (auto >90%, confirm <90%)
- [x] Deduplication (skip exact duplicates)
- [x] UI for confirmation (pending confirmations panel)
- [x] Data source tracking (action_taken, target_table columns)

### 1.10 Polish & Beta (Días 43-50)

**Objetivo**: 10 beta users using the product

**Deliverables**:
- [ ] Error handling polished
- [ ] Loading states
- [ ] Empty states
- [ ] Help text
- [ ] Onboarding tour
- [ ] 10 beta users onboarded
- [ ] Feedback collection

### Fase 1 Success Criteria

| Métrica | Target |
|---------|--------|
| Vertical detection accuracy | ≥85% |
| Discovery success rate | ≥80% |
| Query accuracy (con feedback) | ≥85% |
| P95 query latency | <3s |
| Onboarding completion rate | ≥70% |
| Beta users | 10 |

---

## FASE 2A: BD en la Nube - 20 días

### 2A.1 Cloud DB Connector (Días 51-55)

**Objetivo**: Conectar a MySQL/PostgreSQL en la nube

**Deliverables**:
- [ ] Connection URL parser
- [ ] MySQL async connector (aiomysql)
- [ ] PostgreSQL async connector (asyncpg)
- [ ] SQL Server connector (aioodbc)
- [ ] Connection test endpoint
- [ ] Secure credential storage

### 2A.2 DB Introspection (Días 56-60)

**Objetivo**: Introspección completa de BD remotas

**Deliverables**:
- [ ] Schema introspection queries (MySQL, PG, MSSQL)
- [ ] Foreign key detection
- [ ] Trigger detection
- [ ] Stored procedure detection
- [ ] Data sampling (statistics only)
- [ ] Introspection result storage

### 2A.3 Remote Query Execution (Días 61-65)

**Objetivo**: Ejecutar queries directamente en BD del cliente

**Deliverables**:
- [ ] Remote query executor
- [ ] Timeout handling
- [ ] Error handling
- [ ] Query result formatting
- [ ] Integration with Text-to-SQL engine

### 2A.4 UI: Database Connections (Días 66-70)

**Objetivo**: UI para agregar y gestionar conexiones

**Deliverables**:
- [ ] Add connection form (URL input)
- [ ] Connection test UI
- [ ] Connection list view
- [ ] Connection status indicator
- [ ] Re-introspect button
- [ ] Delete connection

### Fase 2A Success Criteria

| Métrica | Target |
|---------|--------|
| Supported databases | MySQL, PostgreSQL, SQL Server |
| Connection success rate | ≥95% |
| Introspection success rate | ≥90% |
| Query accuracy | Same as Phase 1 (≥85%) |
| Query latency (remote) | <5s |

---

## FASE 2B: BD Locales (Agent) - 40 días

### 2B.1 Agent Core (Días 71-80)

**Objetivo**: Agent básico que conecta a Cloud

**Tecnología**: Tauri (Rust + Web UI)

**Deliverables**:
- [ ] Tauri project setup
- [ ] WebSocket client (connects to Cloud)
- [ ] Auto-reconnection logic
- [ ] System tray icon
- [ ] Basic settings UI
- [ ] Auto-start on boot (optional)

### 2B.2 Agent DB Discovery (Días 81-88)

**Objetivo**: Agent detecta BD locales automáticamente

**Deliverables**:
- [ ] SoftRestaurant detection (Firebird process)
- [ ] Aspel detection
- [ ] Generic SQL Server Express detection
- [ ] Generic MySQL local detection
- [ ] Database list UI in agent
- [ ] Manual connection config

### 2B.3 Agent Query Execution (Días 89-95)

**Objetivo**: Agent ejecuta queries localmente

**Deliverables**:
- [ ] Firebird driver (for SoftRestaurant)
- [ ] Query executor
- [ ] Result serialization
- [ ] WebSocket message handling
- [ ] Timeout handling
- [ ] Error reporting

### 2B.4 Cloud WebSocket Hub (Días 96-100)

**Objetivo**: Cloud maneja conexiones de agents

**Deliverables**:
- [ ] WebSocket server (Hono)
- [ ] Agent authentication
- [ ] Agent registry (which agents are online)
- [ ] Query routing to correct agent
- [ ] Response correlation
- [ ] Offline handling

### 2B.5 SoftRestaurant Integration (Días 101-108)

**Objetivo**: Integración completa con SoftRestaurant

**Deliverables**:
- [ ] SoftRestaurant schema knowledge (tablas principales)
- [ ] Vertical knowledge: restaurante (aplicar automáticamente)
- [ ] Common queries mapping
- [ ] Documentation for users
- [ ] Testing with real SoftRestaurant DB

### 2B.6 Agent Distribution (Días 109-110)

**Objetivo**: Agent listo para distribuir

**Deliverables**:
- [ ] Windows installer (.exe)
- [ ] macOS installer (.dmg)
- [ ] Download page on iavoqado.com
- [ ] Auto-update mechanism
- [ ] Version checking

### Fase 2B Success Criteria

| Métrica | Target |
|---------|--------|
| Agent installation success | ≥90% |
| SoftRestaurant detection | ≥95% |
| Agent connection stability | ≥99% uptime when PC is on |
| Query latency (via Agent) | <3s |
| Query accuracy | Same as Phase 1 (≥85%) |

---

## FASE 3: Integraciones (Post-lanzamiento)

### 3.1 Shopify Integration

**Deliverables**:
- [ ] Shopify OAuth flow
- [ ] Orders sync
- [ ] Products sync
- [ ] Customers sync
- [ ] Inventory sync

### 3.2 WooCommerce Integration

**Deliverables**:
- [ ] WooCommerce REST API client
- [ ] Same syncs as Shopify

### 3.3 Generic REST API

**Deliverables**:
- [ ] OpenAPI spec parser
- [ ] Generic API connector
- [ ] Custom field mapping UI

---

## Timeline Summary

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              TIMELINE                                        │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   Semana   1  2  3  4  5  6  7  8  9  10 11 12 13 14 15 16 17 18 19 20     │
│           ├──┴──┴──┴──┴──┴──┴──┴──┼──┴──┴──┴──┼──┴──┴──┴──┴──┴──┴──┴──┤     │
│           │                       │           │                       │     │
│           │     FASE 1: MVP       │  FASE 2A  │     FASE 2B: AGENT    │     │
│           │     (Archivos)        │ (BD Nube) │    (BD Locales)       │     │
│           │                       │           │                       │     │
│           │  • Upload Excel       │  • MySQL  │  • Tauri Agent        │     │
│           │  • Discovery          │  • PG     │  • SoftRestaurant     │     │
│           │  • Text-to-SQL        │  • MSSQL  │  • WebSocket          │     │
│           │  • Chat UI            │  • Direct │  • Firebird           │     │
│           │  • 10 beta users      │    query  │                       │     │
│           │                       │           │                       │     │
│           └───────────────────────┴───────────┴───────────────────────┘     │
│                                                                              │
│   Mes          1         2              3              4         5          │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

**Objetivo**: 10 beta users using the product

**Deliverables**:
- [ ] Error handling polished
- [ ] Loading states
- [ ] Empty states
- [ ] Help text
- [ ] Onboarding tour
- [ ] 10 beta users onboarded
- [ ] Feedback collection

---

## 14. Environment Variables

```bash
# .env.example

# ===================
# General
# ===================
NODE_ENV=development
PORT=3001

# ===================
# Auth
# ===================
JWT_SECRET=your-super-secret-jwt-key
BETTER_AUTH_SECRET=your-better-auth-secret

# ===================
# Database (Turso)
# ===================
TURSO_DATABASE_URL=libsql://your-db.turso.io
TURSO_AUTH_TOKEN=your-turso-token

# ===================
# Storage (Cloudflare R2)
# ===================
R2_ACCOUNT_ID=your-cloudflare-account-id
R2_ACCESS_KEY_ID=your-r2-access-key
R2_SECRET_ACCESS_KEY=your-r2-secret-key
R2_BUCKET_NAME=iavoqado-data
R2_PUBLIC_URL=https://your-bucket.r2.cloudflarestorage.com

# ===================
# LLM APIs
# ===================
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_AI_API_KEY=...

# ===================
# Analytics Engine
# ===================
ANALYTICS_ENGINE_URL=http://localhost:8000
ANALYTICS_ENGINE_API_KEY=internal-secret-key

# ===================
# Frontend
# ===================
NEXT_PUBLIC_API_URL=http://localhost:3001
NEXT_PUBLIC_APP_URL=http://localhost:3000

# ===================
# Feature Flags
# ===================
ENABLE_EXPERIMENTS=false
ENABLE_ENTERPRISE_TIER=false
```

---

## 15. Success Criteria

### MVP Success (Week 8)

| Metric | Target |
|--------|--------|
| Vertical detection accuracy | ≥85% |
| Discovery success rate | ≥80% |
| Query accuracy (with feedback) | ≥85% |
| P95 query latency | <3s |
| Onboarding completion rate | ≥70% |
| Beta users | 10 |

### Month 3 Targets

| Metric | Target |
|--------|--------|
| Paying users | 50 |
| MRR | $2,000 |
| Query accuracy | ≥90% |
| NPS | ≥40 |
| Churn | <10% monthly |

---

## Quick Start

```bash
# Clone
git clone <repo>
cd iavoqado

# Install
pnpm install

# Setup env
cp .env.example .env
# Edit .env with your keys

# Start databases (Docker)
docker-compose up -d

# Run migrations
pnpm db:migrate

# Start development
pnpm dev

# Test
curl http://localhost:3001/health
curl http://localhost:8000/health
```

---

**END OF TECHNICAL SPECIFICATION v2.0**

Para implementar, sigue las phases en orden. Cada phase tiene deliverables claros.
No avances a la siguiente phase hasta completar los deliverables de la actual.