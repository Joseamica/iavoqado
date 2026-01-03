# IAvoqado - Contexto para Claude Code CLI

> **CRÍTICO**: Lee este documento COMPLETO antes de escribir código. IAvoqado NO es un simple "BI conversacional con Text-to-SQL". Es un **AI Business Agent** que razona sobre datos Y conocimiento.

---

## Qué Estamos Construyendo

**IAvoqado** = Un analista de negocio AI que entiende TODO sobre una empresa mexicana y responde preguntas complejas.

### Ejemplo de lo que DEBE poder responder:

```
Usuario: "Ana mi mejor clienta dejó de venir, ¿por qué?"

IAvoqado necesita:
1. Identificar quién es Ana (buscar en clientes)
2. Verificar si es la "mejor clienta" (query de ranking)
3. Detectar que "dejó de venir" (análisis de frecuencia)
4. Buscar eventos correlacionados (cambios de precio, personal, etc.)
5. Generar hipótesis y respuesta

Respuesta:
"Ana García es tu mejor clienta - $47,200 desde 2021, venía cada 4 días.
 Su última visita fue hace 43 días. Encontré:
 
 📊 El 15 de noviembre subiste precios 15%
 👤 Roberto, su mesero habitual, renunció el 20 de noviembre
 📍 Abriste sucursal en Polanco - Ana vive en Polanco
 
 ¿Quieres que te prepare un mensaje para contactarla?"
```

**Esto NO es un simple Text-to-SQL. Es un agente que razona.**

---

## ⚠️ ESCALABILIDAD: REQUISITO NO NEGOCIABLE

> **CRÍTICO**: Todo código que escribas DEBE ser escalable. Las PYMEs mexicanas son CAÓTICAS con sus datos. No asumas archivos limpios ni uploads pequeños.

### La Realidad de Nuestros Usuarios

```
USUARIO TÍPICO: Dueño de restaurante en CDMX

Lo que tiene:
├── 847 archivos Excel (algunos de 2015, otros de ayer)
├── 200+ PDFs de facturas escaneadas (algunos chuecas, borrosos)
├── 50 fotos de tickets de proveedores (tomadas con celular)
├── 30 contratos en Word (algunos son .doc de Office 2003)
├── CSVs exportados de 5 sistemas POS diferentes
├── Estados de cuenta bancarios en PDF (tablas complejas)
└── "Un archivo que no sé qué es pero creo que es importante"

Tamaño total: 12-50 GB
Organización: NINGUNA
Nomenclatura: "ventas_final_v2_CORREGIDO_ahora_si.xlsx"
```

### Por Qué Esto Importa

1. **NO son archivos uniformes**: Un usuario puede subir Excel de 3 columnas Y otro de 200 columnas en el mismo batch
2. **NO son tamaños predecibles**: Desde un TXT de 1KB hasta un Excel de 500MB con 2 millones de filas
3. **NO están limpios**: Filas vacías, columnas basura, datos mezclados, encoding roto
4. **NO los suben de a uno**: Pueden arrastrar 100 archivos de golpe
5. **NO van a esperar**: Si tarda más de 30 segundos, cierran la pestaña

### Reglas de Escalabilidad (OBLIGATORIAS)

| ❌ NUNCA | ✅ SIEMPRE |
|----------|------------|
| `for file in files: await process(file)` | `Promise.allSettled` con batches |
| Procesar todo síncrono | Modo async para uploads grandes |
| Cargar archivo completo en memoria | Streaming cuando sea posible |
| Un solo worker | Concurrencia limitada (5-10 paralelos) |
| Bloquear UI hasta terminar | Retornar inmediato + polling de estado |
| Asumir que el archivo es pequeño | Siempre verificar tamaño antes |

### Límites y Umbrales Actuales

```typescript
// API Gateway - projects.ts
const MAX_CONCURRENT_UPLOADS = 10;      // Archivos subiendo a R2 en paralelo
const LARGE_UPLOAD_THRESHOLD = 10;      // >10 archivos = modo async
const LARGE_SIZE_THRESHOLD = 50 * 1024 * 1024; // >50MB total = modo async

// Analytics Service - analytics.ts
const BATCH_CONCURRENCY = 5;            // Archivos procesados en paralelo
```

### Flujo Escalable de Upload

```
Usuario arrastra 100 archivos (15GB total)
        ↓
API Gateway detecta: isLargeUpload = true
        ↓
Upload a R2: [10 paralelos] → [10 paralelos] → ... (10 batches)
        ↓
Insert DB: 100 inserts en paralelo con Promise.allSettled
        ↓
Return INMEDIATO: { async: true, status: "processing" }
        ↓
Background: processIncremental en batches de 5
        ↓
Frontend: Polling cada 5s para actualizar UI
```

### Tipos de Archivo que DEBES Soportar

| Categoría | Formatos | Tamaño Típico | Notas |
|-----------|----------|---------------|-------|
| Hojas de cálculo | .xlsx, .xls, .csv, .ods | 1KB - 500MB | El más común, puede tener millones de filas |
| Documentos | .pdf, .docx, .doc, .txt, .md | 10KB - 50MB | PDFs pueden tener tablas O texto O ambos |
| Imágenes | .jpg, .png, .jpeg, .heic | 100KB - 20MB | Tickets, facturas, menús escaneados |
| Comprimidos | .zip (futuro) | 1MB - 10GB | Usuarios van a querer subir carpetas |

### Cuando Escribas Código, Pregúntate:

1. ¿Qué pasa si hay 1000 archivos? → Usa batches
2. ¿Qué pasa si un archivo pesa 1GB? → No cargues todo en memoria
3. ¿Qué pasa si el proceso tarda 5 minutos? → Hazlo async
4. ¿Qué pasa si 50 requests llegan al mismo tiempo? → Limita concurrencia
5. ¿Qué pasa si un archivo está corrupto? → No debe tumbar los otros

**Si tu código no responde estas preguntas, NO ESTÁ LISTO.**

---

## Fase Actual: FASE 1 - ARCHIVOS (MVP)

```
FASE 1: ARCHIVOS (MVP)         ← ESTAMOS AQUÍ
════════════════════════
Upload de TODO tipo de archivo → Business Discovery → Agent

  FASE 1A: Core (Sem 1-6)      → Infraestructura + Discovery + Agent básico
  FASE 1B: Extended (Sem 7-8)  → PDF, Imágenes, OCR
  FASE 1C: Knowledge (Sem 9-10)→ RAG completo, preguntas complejas

FASE 2A: BD en la Nube         (después)
FASE 2B: BD Locales + Agent    (después)
```

---

## Arquitectura: AI Business Agent

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         ARQUITECTURA COMPLETA                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   Usuario: "Ana mi mejor clienta dejó de venir, ¿por qué?"                  │
│                                    │                                         │
│                                    ▼                                         │
│   ┌────────────────────────────────────────────────────────────────────┐    │
│   │                                                                     │    │
│   │                         AGENT CORE                                  │    │
│   │                         ──────────                                  │    │
│   │                                                                     │    │
│   │   1. QUERY UNDERSTANDING                                            │    │
│   │      Extrae: entidades, afirmaciones, objetivo                      │    │
│   │                                                                     │    │
│   │   2. PLANNING                                                       │    │
│   │      Genera plan de pasos para responder                           │    │
│   │                                                                     │    │
│   │   3. EXECUTION                                                      │    │
│   │      Ejecuta cada paso usando herramientas                         │    │
│   │                                                                     │    │
│   │   4. REASONING                                                      │    │
│   │      Analiza resultados, encuentra patrones                        │    │
│   │                                                                     │    │
│   │   5. SYNTHESIS                                                      │    │
│   │      Genera respuesta coherente con recomendaciones                │    │
│   │                                                                     │    │
│   └───────────────────────────────┬────────────────────────────────────┘    │
│                                   │                                          │
│                                   │ Usa herramientas                         │
│                                   │                                          │
│   ┌───────────────────────────────┼───────────────────────────────────┐     │
│   │                               │                                    │     │
│   │  ┌─────────────┐  ┌──────────┴──────────┐  ┌─────────────┐       │     │
│   │  │             │  │                      │  │             │       │     │
│   │  │  SQL Tool   │  │   Knowledge Tool     │  │ Stats Tool  │       │     │
│   │  │             │  │                      │  │             │       │     │
│   │  │ • SELECT    │  │ • Buscar en docs     │  │ • Trends    │       │     │
│   │  │ • JOIN      │  │ • Contratos          │  │ • Anomalies │       │     │
│   │  │ • Aggregate │  │ • Políticas          │  │ • Forecast  │       │     │
│   │  │ • Compare   │  │ • Recetas            │  │ • Correlate │       │     │
│   │  │             │  │ • Cualquier texto    │  │             │       │     │
│   │  └──────┬──────┘  └──────────┬───────────┘  └──────┬──────┘       │     │
│   │         │                    │                     │              │     │
│   │         ▼                    ▼                     ▼              │     │
│   │  ┌─────────────┐      ┌─────────────┐      ┌─────────────┐       │     │
│   │  │   DuckDB    │      │  Vector DB  │      │  Business   │       │     │
│   │  │   (Datos)   │      │(Conocimiento│      │  Context    │       │     │
│   │  │             │      │             │      │             │       │     │
│   │  │ • ventas    │      │ • Contratos │      │ • Reglas    │       │     │
│   │  │ • clientes  │      │ • Manuales  │      │ • Entidades │       │     │
│   │  │ • empleados │      │ • Recetas   │      │ • Relaciones│       │     │
│   │  │ • inventario│      │ • Políticas │      │             │       │     │
│   │  └─────────────┘      └─────────────┘      └─────────────┘       │     │
│   │                                                                    │     │
│   │                        DATA STORES                                 │     │
│   └────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Tipos de Preguntas (Taxonomía)

El Agent debe manejar TODOS estos niveles:

| Nivel | Ejemplo | Complejidad |
|-------|---------|-------------|
| 1. Lookup | "¿Cuánto vendí ayer?" | 1 query |
| 2. Agregación | "Top 5 productos" | 1 query + format |
| 3. Comparación | "Ventas vs mes pasado" | 2+ queries + cálculo |
| 4. Tendencia | "¿Ventas subiendo o bajando?" | Query + análisis estadístico |
| 5. Anomalía | "¿Algo raro esta semana?" | Detección de outliers |
| 6. Causalidad | "¿Por qué bajaron ventas el martes?" | Multi-step + correlación |
| 7. Entidad | "¿Por qué Ana dejó de venir?" | Identificar + validar + analizar |
| 8. Predicción | "¿Cuánto venderé este mes?" | Histórico + proyección |
| 9. Recomendación | "¿Debería subir precios?" | Análisis completo + sugerencia |
| 10. Conocimiento | "¿Qué dice mi contrato con Coca-Cola?" | RAG puro |
| 11. Híbrido | "¿Cuánto cuesta hacer tacos al pastor?" | RAG (receta) + SQL (precios) |

---

## Business Discovery: El "Cerebro" del Negocio

### Qué Archivos Sube el Usuario

```
DATOS OPERATIVOS (→ DuckDB)
───────────────────────────
📊 ventas_2024.xlsx
📊 inventario.csv
📊 empleados.xlsx
📊 estado_cuenta_banco.pdf (tiene tablas)
🖼️ ticket_proveedor.jpg (OCR → tabla)

DOCUMENTOS DE CONOCIMIENTO (→ Vector DB)
────────────────────────────────────────
📄 contrato_coca_cola.pdf
📄 contrato_bimbo.pdf
📄 manual_empleados.docx
📄 recetas.docx
📄 politica_devoluciones.docx
📄 plan_negocio.md
📄 notas.txt

MIXTOS (→ Ambos)
────────────────
📄 menu.pdf (precios → tabla, descripciones → conocimiento)
📄 catalogo.xlsx (productos → tabla, descripciones → conocimiento)
```

### Qué Hace el Discovery

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    BUSINESS DISCOVERY ENGINE                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   PASO 1: Procesar cada archivo                                             │
│   ─────────────────────────────                                             │
│                                                                              │
│   Para cada archivo:                                                         │
│   • Detectar tipo (mime + extensión)                                        │
│   • Si tiene datos tabulares → Extraer tablas                               │
│   • Si tiene texto → Extraer y chunkear                                     │
│   • Si es imagen → OCR, detectar si es ticket/factura                       │
│                                                                              │
│   PASO 2: Extraer entidades de TODOS los archivos                           │
│   ─────────────────────────────────────────────────                         │
│                                                                              │
│   De contrato_coca_cola.pdf extraer:                                        │
│   → Proveedor: "Coca-Cola FEMSA"                                            │
│   → Términos: 30 días pago, 5% descuento pronto pago                        │
│   → Contacto: Juan Pérez, 555-1234                                          │
│   → Crear/actualizar registro en tabla "proveedores"                        │
│                                                                              │
│   De recetas.docx extraer:                                                  │
│   → Receta: "Tacos al Pastor"                                               │
│   → Ingredientes: carne 200g, tortilla 5pz, piña 50g...                    │
│   → Crear tabla "recetas" con ingredientes                                  │
│   → Relacionar con tabla "inventario"                                       │
│                                                                              │
│   De manual_empleados.docx extraer:                                         │
│   → Regla: "3 faltas = despido"                                             │
│   → Regla: "Propinas 70% mesero, 30% cocina"                               │
│   → Guardar como Business Rules                                             │
│                                                                              │
│   PASO 3: Detectar relaciones                                               │
│   ───────────────────────────                                               │
│                                                                              │
│   • ventas.cliente_id → clientes.id                                         │
│   • ventas.empleado_id → empleados.id                                       │
│   • inventario.proveedor_id → proveedores.id                               │
│   • recetas.ingredientes → inventario.nombre                               │
│   • menu.producto → recetas.nombre                                          │
│                                                                              │
│   PASO 4: Preguntas de confirmación                                         │
│   ─────────────────────────────────                                         │
│                                                                              │
│   "En tu Excel de ventas hay columna 'Emp'. ¿Es el ID del empleado?"       │
│   "Tu receta usa 'carne de cerdo'. En inventario tienes 'Cerdo kg'. ¿Son   │
│    lo mismo?"                                                               │
│   "Encontré 2 proveedores (Coca-Cola, Bimbo). ¿Tienes más?"                │
│                                                                              │
│   PASO 5: Generar Business Context                                          │
│   ────────────────────────────────                                          │
│                                                                              │
│   OUTPUT:                                                                    │
│   • Schema Registry (estructura de tablas + relaciones)                     │
│   • Entity Graph (clientes, proveedores, empleados, productos)              │
│   • Business Rules (políticas, términos, reglas)                            │
│   • Knowledge Base (documentos indexados en Vector DB)                      │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Tablas que Discovery Crea/Detecta

Por vertical, Discovery busca crear estas tablas:

```
RESTAURANTE
───────────
ventas          (transacciones)
clientes        (si hay datos)
empleados       (personal)
inventario      (insumos)
proveedores     (extraídos de contratos + compras)
menu            (productos y precios)
recetas         (ingredientes por platillo)
compras         (a proveedores)
gastos          (renta, servicios)

RETAIL
──────
ventas
clientes
empleados
productos       (catálogo)
inventario
proveedores
compras
categorias
devoluciones

SERVICIOS
─────────
citas
clientes
empleados
servicios       (catálogo)
productos       (si venden)
membresias      (si aplica)
```

---

## Tech Stack (NO CAMBIAR)

### Core

| Componente | Tecnología | Notas |
|------------|------------|-------|
| **Monorepo** | Turborepo + pnpm | NO npm ni yarn |
| **API Gateway** | Bun + Hono | NO Express ni Node |
| **Analytics Engine** | Python + FastAPI | Procesamiento pesado |
| **Frontend** | Next.js 15 + React 19 | App Router |
| **UI** | shadcn/ui + Tailwind | NO Material UI |
| **DB Metadata** | Turso (libSQL) | Usuarios, proyectos |
| **DB Analytics** | DuckDB | Datos del negocio |
| **DB Knowledge** | Turso Vector o pgvector | Embeddings |
| **ORM** | Drizzle | NO Prisma |
| **Storage** | Cloudflare R2 | Archivos |
| **Auth** | Better Auth | NO NextAuth |
| **LLM** | Vercel AI SDK | Multi-provider |

### File Processing (Python)

| Tipo | Librería |
|------|----------|
| Excel | `openpyxl`, `pandas` |
| CSV | `pandas` |
| PDF (tablas) | `tabula-py`, `camelot` |
| PDF (texto) | `pdfplumber`, `PyPDF2` |
| Word | `python-docx` |
| Imágenes | `pytesseract`, `Pillow` |
| OCR tablas | `img2table` |
| Embeddings | `sentence-transformers` |

---

## Estructura del Proyecto

```
iavoqado/
├── apps/
│   ├── api-gateway/                 # Bun + Hono
│   │   └── src/
│   │       ├── routes/
│   │       ├── middleware/
│   │       └── index.ts
│   │
│   ├── analytics-engine/            # Python + FastAPI
│   │   └── app/
│   │       ├── services/
│   │       │   ├── parsers/         # Por tipo de archivo
│   │       │   │   ├── excel.py
│   │       │   │   ├── csv_parser.py
│   │       │   │   ├── pdf.py
│   │       │   │   ├── word.py
│   │       │   │   ├── image.py
│   │       │   │   └── router.py    # Detecta tipo y enruta
│   │       │   │
│   │       │   ├── discovery/       # Business Discovery
│   │       │   │   ├── engine.py    # Orquestador principal
│   │       │   │   ├── entity_extractor.py
│   │       │   │   ├── relationship_finder.py
│   │       │   │   ├── vertical_detector.py
│   │       │   │   └── schema_builder.py
│   │       │   │
│   │       │   ├── agent/           # AI Agent
│   │       │   │   ├── core.py      # Agent principal
│   │       │   │   ├── planner.py   # Genera plan de pasos
│   │       │   │   ├── executor.py  # Ejecuta herramientas
│   │       │   │   └── synthesizer.py
│   │       │   │
│   │       │   ├── tools/           # Herramientas del Agent
│   │       │   │   ├── sql_tool.py
│   │       │   │   ├── knowledge_tool.py
│   │       │   │   └── stats_tool.py
│   │       │   │
│   │       │   ├── knowledge/       # Vector DB + RAG
│   │       │   │   ├── embeddings.py
│   │       │   │   ├── chunker.py
│   │       │   │   └── retriever.py
│   │       │   │
│   │       │   └── llm/
│   │       │       ├── client.py
│   │       │       └── prompts.py
│   │       │
│   │       └── routes/
│   │
│   └── web/                         # Next.js 15
│       └── src/
│           ├── app/
│           └── components/
│
├── packages/
│   ├── shared-types/                # TypeScript types
│   ├── database/                    # Drizzle schemas
│   └── llm-client/                  # Cliente LLM unificado
│
└── config/
    ├── models.yaml                  # Configuración de LLMs
    └── verticals/                   # Conocimiento por vertical
        ├── restaurant.yaml
        ├── retail.yaml
        └── services.yaml
```

---

## Flujo Completo

```
1. UPLOAD
   Usuario sube TODOS sus archivos
   → API Gateway recibe
   → Guarda en R2
   → Envía a Analytics Engine

2. FILE PROCESSING
   Para cada archivo:
   → Detectar tipo
   → Extraer tablas (si hay) → lista de DataFrames
   → Extraer texto (si hay) → lista de chunks
   → OCR si es imagen

3. BUSINESS DISCOVERY
   Con todos los archivos procesados:
   → Detectar vertical (restaurante, retail, etc.)
   → Extraer entidades de documentos
   → Encontrar relaciones entre tablas
   → Generar preguntas de confirmación

4. USER ONBOARDING
   Usuario responde preguntas:
   → "¿Esta columna es el ID del empleado?"
   → "¿Estos dos productos son el mismo?"
   → Respuestas enriquecen el contexto

5. BUILD STORES
   Con todo confirmado:
   → Crear tablas en DuckDB (datos)
   → Crear embeddings en Vector DB (conocimiento)
   → Generar Schema Registry
   → Guardar Business Rules
   → Construir Entity Graph

6. AGENT READY
   Usuario hace pregunta:
   → Agent entiende qué quiere saber
   → Planea pasos necesarios
   → Ejecuta queries SQL + búsquedas RAG
   → Razona sobre resultados
   → Genera respuesta con recomendaciones
```

---

## Cosas que NO Hacer

| ❌ NO | ✅ SÍ |
|-------|-------|
| Asumir que solo hay Excel/CSV | Soportar TODO tipo de archivo |
| Text-to-SQL simple (1 query) | Agent multi-step que razona |
| Solo datos numéricos | Datos + Conocimiento de documentos |
| Ignorar documentos Word/PDF | Extraer entidades y reglas de ellos |
| Hardcodear modelos LLM | Usar config/models.yaml |
| Usar Express/Node | Usar Bun + Hono |
| Usar Prisma | Usar Drizzle |
| Implementar Fase 2 | Solo Fase 1 por ahora |
| Procesar archivos secuencialmente | Usar batches + Promise.allSettled |
| Bloquear hasta que termine | Modo async + retorno inmediato |
| Asumir uploads pequeños | Siempre verificar tamaño, planear para 50GB |
| Cargar todo en memoria | Streaming para archivos grandes |

---

## Variables de Entorno

```bash
# Auth
BETTER_AUTH_SECRET=

# Database
TURSO_DATABASE_URL=
TURSO_AUTH_TOKEN=

# Storage
R2_ACCOUNT_ID=
R2_ACCESS_KEY_ID=
R2_SECRET_ACCESS_KEY=
R2_BUCKET_NAME=

# LLMs
OPENAI_API_KEY=
ANTHROPIC_API_KEY=

# Internal
ANALYTICS_ENGINE_URL=http://localhost:8000
```

---

## Comandos

```bash
pnpm install          # Instalar dependencias
pnpm dev              # Desarrollo (todos los servicios)
pnpm build            # Build producción
pnpm typecheck        # Verificar tipos
pnpm db:generate      # Generar migraciones
pnpm db:migrate       # Aplicar migraciones
```

---

## FAQ para Claude Code

**P: ¿Dónde va la lógica principal del Agent?**
R: `apps/analytics-engine/app/services/agent/core.py`

**P: ¿Dónde se procesan los archivos?**
R: `apps/analytics-engine/app/services/parsers/` - un archivo por tipo

**P: ¿Dónde está el Business Discovery?**
R: `apps/analytics-engine/app/services/discovery/engine.py`

**P: ¿Cómo se extrae conocimiento de documentos?**
R: `apps/analytics-engine/app/services/knowledge/` - chunking + embeddings + retrieval

**P: ¿Dónde se definen las herramientas del Agent?**
R: `apps/analytics-engine/app/services/tools/` - sql_tool, knowledge_tool, stats_tool

**P: ¿Cómo sé qué vertical es?**
R: `apps/analytics-engine/app/services/discovery/vertical_detector.py`

---

## Próximo Paso

Si empiezas desde cero:

```
1. Setup monorepo con Turborepo
2. Setup api-gateway (Bun + Hono)
3. Setup analytics-engine (Python + FastAPI)
4. Setup web (Next.js 15)
5. Implementar File Router (detectar tipo)
6. Implementar parsers básicos (Excel, CSV)
7. Implementar Discovery Engine básico
8. Implementar Agent Core básico
9. Implementar SQL Tool
10. Probar flujo completo con Excel simple
```

---

## RECUERDA

**IAvoqado NO es un chatbot con Text-to-SQL.**

Es un **AI Business Agent** que:
- Entiende TODO el negocio (datos + documentos)
- Razona sobre preguntas complejas
- Ejecuta múltiples pasos para responder
- Genera hipótesis y recomendaciones
- **ESCALA a miles de archivos y decenas de GB sin pestañear**

La pregunta "Ana dejó de venir, ¿por qué?" DEBE poder responderse.

**Y cuando el usuario suba 500 archivos de golpe, el sistema DEBE seguir funcionando.**