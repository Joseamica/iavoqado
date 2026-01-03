# IAvoqado: Plan de Negocio v2.0
## AI Business Agent para Comercios Mexicanos

> **Documento para**: Decisiones estratégicas, pitch, stakeholders
> **Última actualización**: Diciembre 2025
> **Documentos relacionados**: `CONTEXT.md` (resumen), `TECHNICAL-SPEC-v2.md` (implementación)

---

## Resumen Ejecutivo

**IAvoqado** es un AI Business Agent que actúa como analista de negocio virtual para comercios mexicanos.

### El Problema
El 95% de los comercios mexicanos tienen datos y documentos dispersos pero no pueden usarlos:
- Excel de ventas que no saben analizar
- Contratos olvidados en carpetas
- Conocimiento en la cabeza del dueño que se pierde
- Reportes de POS que no responden preguntas reales

Las soluciones existentes son muy caras ($400+/mes), muy técnicas, están en inglés, o solo responden preguntas simples ("¿cuánto vendí?") pero no complejas ("¿por qué mi mejor cliente dejó de venir?").

### La Solución
Un **AI Agent** que entiende TODO sobre tu negocio y responde preguntas complejas:

```
Usuario: "Ana mi mejor clienta dejó de venir, ¿por qué?"

IAvoqado: "Ana García es tu mejor clienta - $47,200 desde 2021.
          Su última visita fue hace 43 días. Encontré:
          
          📊 El 15 de noviembre subiste precios 15%
          👤 Roberto, su mesero habitual, renunció el 20 de noviembre
          📍 Abriste sucursal en Polanco - Ana vive en Polanco
          
          ¿Quieres que te prepare un mensaje para contactarla?"
```

**Esto NO es un simple chatbot.** Es un agente que razona:
- Analiza datos operativos (ventas, inventario, empleados)
- Entiende documentos (contratos, recetas, políticas)
- Detecta patrones y anomalías
- Genera hipótesis y recomendaciones

**Fuentes de datos soportadas:**
- **Archivos**: Excel, CSV, PDF, Word, imágenes, TXT (CUALQUIER archivo)
- **Bases de datos**: MySQL, PostgreSQL, SQL Server
- **Integraciones**: SoftRestaurant, Aspel, ContPAQ, Shopify
- **Data warehouses**: BigQuery, Snowflake (Enterprise)

### Diferenciadores Clave
| # | Diferenciador | Competencia |
|---|---------------|-------------|
| 1 | **AI Agent que razona**, no solo Text-to-SQL | Solo queries simples |
| 2 | **Datos + Conocimiento** (analiza contratos, recetas, políticas) | Solo datos numéricos |
| 3 | Cualquier fuente de datos (Excel, MySQL, POS) | Requieren data warehouse |
| 4 | Multi-vertical (resto, retail, belleza, servicios) | Solo un vertical |
| 5 | Español nativo + contexto mexicano | Inglés-first |
| 6 | **$29/mes** | $400+/mes o $15,000/mes por analista humano |

### Oportunidad
- **TAM México**: ~4.5M comercios (restaurantes + retail + belleza + servicios)
- **SAM**: ~500K comercios digitalizados con Excel/sistemas
- **SOM Año 1**: 1,000 comercios = $540K ARR

### Modelo de Negocio
SaaS con tiers: Starter ($29), Profesional ($99), Business ($249), Enterprise (custom)
**Gross margins: 89-95%** gracias a costos de LLM muy bajos (~$0.08/usuario/mes)

### Tracción
- MVP en desarrollo
- Pipeline de 50+ restaurantes interesados (vía Avoqado TPV)
- Primer beta listo en 8 semanas

---

## 1. El Producto

### Visión

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│   "El segundo cerebro de tu negocio. Un analista AI que conoce tus         │
│    ventas, tus contratos, tus recetas, tus políticas - y te ayuda          │
│    a tomar mejores decisiones todos los días."                              │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Tipos de Preguntas que Responde

| Nivel | Ejemplo | Qué requiere |
|-------|---------|--------------|
| Lookup | "¿Cuánto vendí ayer?" | Query simple |
| Comparación | "Ventas vs mes pasado" | 2+ queries |
| Tendencia | "¿Mis ventas van bien?" | Análisis estadístico |
| Causalidad | "¿Por qué bajaron ventas el martes?" | Multi-step + correlación |
| Entidad | "¿Por qué Ana dejó de venir?" | Identificar + analizar |
| Conocimiento | "¿Qué dice mi contrato con Coca-Cola?" | RAG sobre documentos |
| Recomendación | "¿Debería subir precios?" | Análisis + sugerencia |
| Híbrido | "¿Cuánto cuesta hacer tacos al pastor?" | Receta + precios inventario |

### Segmentos Target

| Segmento | Descripción | Fuentes de Datos Típicas | Ejemplo |
|----------|-------------|--------------------------|---------|
| **Micro** | 1 local, dueño = operador | 2-10 archivos Excel/mes | Estética "Lupita" |
| **Pequeño** | 1-3 locales, sin IT | Excel + 1 POS (SoftRestaurant, etc.) | Taquería "El Güero" (3 sucursales) |
| **Mediano** | 4-20 locales, quizá 1 persona de sistemas | POS + MySQL/PostgreSQL + Excel | Cadena de cafeterías regional |
| **Cadena** | 20-100+ locales, equipo IT | Múltiples BDs, APIs, data warehouse | Franquicia nacional de gimnasios |

### Verticales Iniciales

| Vertical | Sub-segmentos | Datos Comunes | Preguntas Típicas |
|----------|---------------|---------------|-------------------|
| **Alimentos & Bebidas** | Restaurantes, cafeterías, bares, taquerías, fondas | Ventas, inventario, nómina, proveedores | "¿Cuál es mi platillo más rentable?" |
| **Retail** | Tiendas de ropa, zapaterías, abarrotes, ferreterías | Ventas, inventario, compras, clientes | "¿Qué productos debo resurtir?" |
| **Belleza & Bienestar** | Salones, spas, barberías, gimnasios, estudios yoga | Citas, membresías, servicios, productos | "¿Qué servicio genera más ingresos?" |
| **Servicios** | Consultorios, despachos, talleres mecánicos, veterinarias | Citas, servicios, clientes, facturación | "¿Quiénes son mis mejores clientes?" |

---

## 2. Análisis Competitivo

### Competidores por Categoría

#### Text-to-SQL / BI Conversacional

| Competidor | Pricing | Por qué NO gana |
|------------|---------|-----------------|
| **Julius.ai** | $20-50/mes | Lento (10-30s), inglés, no conecta a BDs, no entiende contexto MX |
| **Vanna.ai** | Free/hosted | Requiere data warehouse, muy técnico |
| **Wren AI** | Open source | Requiere modelado previo, no plug-and-play |
| **Seek AI** | $500+/mes | Solo enterprise, inglés |
| **ThoughtSpot** | $$$$ | Enterprise, muy caro |

#### BI Tradicional

| Competidor | Pricing | Por qué NO gana |
|------------|---------|-----------------|
| **Power BI** | $10-20/mes | Requiere saber usarlo, no conversacional |
| **Tableau** | $70+/mes | Muy caro, requiere analista |
| **Metabase** | Free/$85/mes | Necesitas saber SQL |

#### Software Local México

| Competidor | Por qué NO gana |
|------------|-----------------|
| **SoftRestaurant** | Reportes estáticos, no AI, no conversacional |
| **Aspel** | Reportes predefinidos, no analítica real |
| **ContPAQ** | Mismo problema |

### Matriz Competitiva

| Característica | IAvoqado | Julius | Vanna | Power BI | SoftRest |
|----------------|----------|--------|-------|----------|----------|
| Acepta Excel | ✅ | ✅ | ❌ | ✅ | ❌ |
| Conecta a BD | ✅ | ❌ | ✅ | ✅ | N/A |
| BD locales (Agent) | ✅ | ❌ | ❌ | 🟡 | N/A |
| Conversacional | ✅ | ✅ | ✅ | ❌ | ❌ |
| Español nativo | ✅ | ❌ | ❌ | 🟡 | ✅ |
| Contexto MX | ✅ | ❌ | ❌ | ❌ | ✅ |
| Multi-vertical | ✅ | ✅ | ✅ | ✅ | ❌ |
| Sin setup técnico | ✅ | ✅ | ❌ | ❌ | ✅ |
| Query < 3s | ✅ | ❌ | ✅ | ✅ | ✅ |
| Precio PyME | $29+ | $20+ | Free | $10+ | ~$5,000 |

### Posicionamiento

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│   "IAvoqado es el ÚNICO producto que permite a un comerciante mexicano      │
│    conectar sus datos (Excel, SoftRestaurant, o cualquier BD) y             │
│    preguntar en español: '¿Cuánto vendí hoy?' - sin saber Excel,           │
│    sin saber SQL, sin contratar un analista."                               │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘

       Muy técnico              IAVOQADO                    Muy caro
       (Vanna, Metabase)        Sweet Spot                  (Power BI, Rest365)
            │                       │                            │
            └───────────────────────┴────────────────────────────┘
                                    │
                         ✅ Español nativo
                         ✅ Contexto mexicano
                         ✅ Multi-fuente (Excel + BD + Agent)
                         ✅ Sin setup técnico
                         ✅ $29/mes
```

### Ventajas Competitivas (PROS)

| # | Ventaja | Por qué importa |
|---|---------|-----------------|
| 1 | **Español + contexto MX** | Entiende "mesero", "propina", "IVA", "CFDI" |
| 2 | **Multi-fuente** | Excel + BD nube + BD local (SoftRestaurant) |
| 3 | **Discovery-First** | 90%+ accuracy porque entendemos datos antes de generar SQL |
| 4 | **Agent para BD locales** | Único que conecta a SoftRestaurant/Aspel fácilmente |
| 5 | **Conocimiento vertical** | Sabe KPIs de restaurantes, retail, belleza, servicios |
| 6 | **Queries rápidos** | <3s (Text-to-SQL) vs 10-30s (Julius con Python) |
| 7 | **Canal Avoqado** | Cross-sell a clientes existentes de Avoqado TPV |

### Desventajas / Riesgos (CONTRAS)

| # | Riesgo | Mitigación |
|---|--------|------------|
| 1 | Producto nuevo, accuracy no probada | Beta extenso, feedback loop rápido |
| 2 | Agent es fricción | Instalación 1-click, ultra simple |
| 3 | Dependencia de LLMs externos | Model abstraction, podemos cambiar providers |
| 4 | Firebird (SoftRest) es complejo | Invertir en buen driver |
| 5 | Educación del mercado | Marketing enfocado en problema, no solución |
| 6 | CAC alto para PyMEs | Canal Avoqado, partnerships con distribuidores POS |

### Riesgos Estratégicos

| Riesgo | Prob. | Impacto | Mitigación |
|--------|-------|---------|------------|
| Julius agrega español | Media | Alto | Ejecutar rápido, conocimiento vertical profundo |
| OpenAI lanza producto similar | Alta | Medio | Enfoque nicho MX, integraciones locales |
| SoftRestaurant lanza analytics | Baja | Alto | Ser multi-POS, no depender de uno |
| Accuracy insuficiente | Media | Muy alto | Beta extenso, mejora continua |

---

## 3. Arquitectura Multi-Escala

### El Desafío

```
Micro negocio:           Cadena grande:
4 archivos               4,000 archivos
~1,000 filas             ~10,000,000 filas
DuckDB in-memory ✓       DuckDB in-memory ✗ (no escala)
```

### Solución: Arquitectura de 3 Tiers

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

### Auto-Scaling Decision Tree

```python
def determine_tier(project_stats: ProjectStats) -> Tier:
    total_rows = project_stats.total_rows
    total_size_mb = project_stats.total_size_mb
    
    if total_rows < 500_000 and total_size_mb < 100:
        return Tier.EDGE  # DuckDB WASM/embedded
    
    elif total_rows < 50_000_000 and total_size_mb < 10_000:
        return Tier.STANDARD  # DuckDB server
    
    else:
        return Tier.ENTERPRISE  # ClickHouse/Motherduck

# Se re-evalúa cada vez que se sube un archivo
# Si cruza el threshold, migración automática al siguiente tier
```

### Migración Transparente

```
┌──────────────────────────────────────────────────────────────────┐
│  MIGRACIÓN EDGE → STANDARD                                       │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  1. Detectar que proyecto cruza threshold                        │
│     └─> Trigger: upload que lleva total > 100MB                  │
│                                                                   │
│  2. Notificar al usuario                                         │
│     └─> "Tu negocio está creciendo 📈 Estamos optimizando        │
│          tu base de datos para mejor rendimiento."               │
│                                                                   │
│  3. Background migration                                          │
│     └─> Exportar Parquet → Crear DuckDB server → Importar        │
│                                                                   │
│  4. Actualizar proyecto                                           │
│     └─> Cambiar connection string, actualizar tier en metadata   │
│                                                                   │
│  5. Confirmar al usuario                                          │
│     └─> "¡Listo! Tu base de datos ahora es más rápida."          │
│                                                                   │
│  Tiempo total: 2-5 minutos (background)                          │
│  Downtime: 0 (queries se siguen ejecutando en tier anterior)     │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

---

## 3. Discovery Engine Multi-Vertical

### El Reto: Detectar Tipo de Negocio Automáticamente

```
Archivo: "Reporte_Marzo.xlsx"

¿Es ventas de restaurante? ¿Inventario de ferretería? ¿Citas de salón?

El Discovery Engine debe detectar esto SIN preguntarle al usuario.
```

### Vertical Detection Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     VERTICAL DETECTION PIPELINE                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  INPUT: Archivo(s) del usuario                                              │
│                                                                              │
│  STEP 1: COLUMN SIGNATURE ANALYSIS                                          │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │  Columnas detectadas: [fecha, cliente, servicio, precio, duración]  │    │
│  │                                                                      │    │
│  │  Match con signatures conocidas:                                     │    │
│  │    • Restaurante (ventas): fecha, mesa, mesero, total, propina      │    │
│  │    • Retail (ventas): fecha, producto, cantidad, precio, cliente    │    │
│  │    • Salón (citas): fecha, cliente, servicio, duración, estilista  │    │
│  │    • Gym (membresías): cliente, plan, fecha_inicio, fecha_fin       │    │
│  │                                                                      │    │
│  │  → Best match: SALÓN (85% confidence)                               │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
│  STEP 2: VALUE PATTERN ANALYSIS                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │  Valores en columna "servicio":                                      │    │
│  │    ["Corte", "Tinte", "Manicure", "Pedicure", "Tratamiento"]        │    │
│  │                                                                      │    │
│  │  → Confirma: SALÓN DE BELLEZA (95% confidence)                      │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
│  STEP 3: LLM REFINEMENT (si ambiguo)                                        │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │  Prompt: "Analiza estas columnas y valores. ¿Qué tipo de           │    │
│  │           negocio generó estos datos?"                              │    │
│  │                                                                      │    │
│  │  Response: "Salón de belleza o estética. Los servicios incluyen     │    │
│  │            cortes, tintes y tratamientos de uñas."                  │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
│  OUTPUT: { vertical: "belleza", sub_type: "salon", confidence: 0.95 }       │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Schema Registry Templates por Vertical

```typescript
// Cada vertical tiene "conocimiento" pre-cargado

interface VerticalKnowledge {
  vertical: string;
  commonTables: TableTemplate[];
  businessRules: string[];
  commonQueries: QueryTemplate[];
  kpis: KPIDefinition[];
  terminology: Record<string, string[]>;
}

const VERTICAL_KNOWLEDGE: Record<string, VerticalKnowledge> = {
  
  "restaurante": {
    vertical: "restaurante",
    commonTables: [
      { name: "ventas", columns: ["fecha", "monto", "mesa", "mesero", "propina"] },
      { name: "productos", columns: ["nombre", "categoria", "precio", "costo"] },
      { name: "inventario", columns: ["producto", "cantidad", "unidad"] }
    ],
    businessRules: [
      "IVA generalmente incluido (16%)",
      "Propinas no son parte del ingreso del restaurante",
      "Ticket promedio es KPI clave",
      "Rotación de mesas importa en horarios pico"
    ],
    commonQueries: [
      { intent: "ventas_periodo", template: "SUM(monto) WHERE fecha BETWEEN ? AND ?" },
      { intent: "ticket_promedio", template: "AVG(monto) FROM ventas" },
      { intent: "top_productos", template: "GROUP BY producto ORDER BY SUM(monto) DESC" }
    ],
    kpis: [
      { name: "Ticket Promedio", formula: "AVG(monto_total)", unit: "MXN" },
      { name: "Ventas por Mesero", formula: "SUM(monto) GROUP BY mesero", unit: "MXN" }
    ],
    terminology: {
      "cuenta": ["ticket", "nota", "comanda"],
      "mesero": ["waiter", "empleado", "server"],
      "propina": ["tip", "servicio"]
    }
  },

  "retail": {
    vertical: "retail",
    commonTables: [
      { name: "ventas", columns: ["fecha", "producto", "cantidad", "precio", "cliente"] },
      { name: "inventario", columns: ["sku", "producto", "existencia", "minimo"] },
      { name: "compras", columns: ["fecha", "proveedor", "producto", "cantidad", "costo"] }
    ],
    businessRules: [
      "Margen = Precio - Costo",
      "Rotación de inventario es crítica",
      "Productos bajo mínimo necesitan resurtirse",
      "80/20: 20% de productos generan 80% de ventas"
    ],
    commonQueries: [
      { intent: "productos_resurtir", template: "WHERE existencia < minimo" },
      { intent: "margen_producto", template: "(precio - costo) / precio * 100" },
      { intent: "rotacion", template: "ventas / inventario_promedio" }
    ],
    kpis: [
      { name: "Margen Bruto", formula: "(SUM(precio) - SUM(costo)) / SUM(precio) * 100", unit: "%" },
      { name: "Rotación de Inventario", formula: "COGS / Inventario Promedio", unit: "veces/año" }
    ],
    terminology: {
      "sku": ["código", "clave", "artículo"],
      "existencia": ["stock", "inventario", "disponible"],
      "proveedor": ["vendor", "supplier", "distribuidor"]
    }
  },

  "belleza": {
    vertical: "belleza",
    commonTables: [
      { name: "citas", columns: ["fecha", "hora", "cliente", "servicio", "empleado", "precio"] },
      { name: "clientes", columns: ["nombre", "telefono", "email", "ultima_visita"] },
      { name: "servicios", columns: ["nombre", "duracion", "precio", "categoria"] }
    ],
    businessRules: [
      "Ocupación de agenda es KPI clave",
      "Clientes recurrentes vs nuevos",
      "Servicios tienen duración fija para agendar",
      "Productos vendidos además de servicios"
    ],
    commonQueries: [
      { intent: "ocupacion", template: "COUNT(citas) / capacidad_total" },
      { intent: "cliente_frecuente", template: "COUNT(*) GROUP BY cliente ORDER BY COUNT(*) DESC" },
      { intent: "servicio_popular", template: "COUNT(*) GROUP BY servicio" }
    ],
    kpis: [
      { name: "Ocupación", formula: "Horas agendadas / Horas disponibles * 100", unit: "%" },
      { name: "Ticket Promedio", formula: "SUM(precio) / COUNT(DISTINCT cliente)", unit: "MXN" },
      { name: "Retención", formula: "Clientes que regresan / Total clientes * 100", unit: "%" }
    ],
    terminology: {
      "estilista": ["empleado", "colaborador", "especialista"],
      "servicio": ["tratamiento", "procedimiento"],
      "cita": ["reservación", "appointment", "turno"]
    }
  },

  "servicios": {
    vertical: "servicios",
    commonTables: [
      { name: "servicios", columns: ["fecha", "cliente", "descripcion", "monto", "status"] },
      { name: "clientes", columns: ["nombre", "empresa", "contacto", "tipo"] },
      { name: "facturas", columns: ["fecha", "cliente", "monto", "status", "uuid"] }
    ],
    businessRules: [
      "Facturación puede ser diferida del servicio",
      "Clientes B2B vs B2C tienen comportamientos diferentes",
      "Seguimiento de cobranza es importante",
      "CFDI y cumplimiento fiscal"
    ],
    commonQueries: [
      { intent: "por_cobrar", template: "WHERE status = 'pendiente'" },
      { intent: "cliente_valor", template: "SUM(monto) GROUP BY cliente ORDER BY SUM DESC" },
      { intent: "facturacion_mes", template: "SUM(monto) WHERE MONTH(fecha) = ?" }
    ],
    kpis: [
      { name: "Días de Cobranza", formula: "Promedio días entre factura y pago", unit: "días" },
      { name: "Tasa de Cobro", formula: "Cobrado / Facturado * 100", unit: "%" }
    ],
    terminology: {
      "factura": ["cfdi", "comprobante", "recibo"],
      "cliente": ["cuenta", "empresa", "razón social"]
    }
  }
};
```

### Onboarding Adaptativo

```
┌─────────────────────────────────────────────────────────────────┐
│  Crear Nuevo Proyecto                                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ¿Qué tipo de negocio tienes?                                   │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ 🍽️           │  │ 🛒           │  │ 💇           │          │
│  │ Restaurante  │  │ Tienda       │  │ Salón        │          │
│  │ Café, Bar    │  │ Retail       │  │ Spa, Gym     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐                             │
│  │ 🔧           │  │ ❓           │                             │
│  │ Servicios    │  │ Otro /       │                             │
│  │ Profesional  │  │ No sé        │  ← Auto-detecta            │
│  └──────────────┘  └──────────────┘                             │
│                                                                  │
│  ────────────────────────────────────────────────────────       │
│  💡 Si no estás seguro, sube tus archivos y detectamos          │
│     automáticamente tu tipo de negocio.                         │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. Re-Upload & Incremental Data (Actualizado)

### Escenarios por Tamaño de Cliente

| Tamaño | Patrón de Upload | Frecuencia | Volumen |
|--------|------------------|------------|---------|
| **Micro** | Manual, cuando se acuerda | Mensual | 1-5 archivos |
| **Pequeño** | Manual, más consistente | Semanal | 5-20 archivos |
| **Mediano** | Semi-automatizado (dropbox, email) | Diario | 50-200 archivos |
| **Cadena** | Automatizado (API, integraciones) | Real-time | Miles de registros |

### Pipeline Incremental Unificado

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                      INCREMENTAL DATA PIPELINE                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  SOURCES                          INGESTION              STORAGE            │
│  ───────                          ─────────              ───────            │
│                                                                              │
│  ┌─────────────┐                                                            │
│  │ Manual      │──┐                                                         │
│  │ Upload      │  │                                                         │
│  └─────────────┘  │                                                         │
│                   │           ┌──────────────┐      ┌──────────────┐        │
│  ┌─────────────┐  │           │              │      │              │        │
│  │ Email       │──┼──────────▶│   INGESTION  │─────▶│   UNIFIED    │        │
│  │ Forward     │  │           │    ENGINE    │      │   DATA LAKE  │        │
│  └─────────────┘  │           │              │      │   (Parquet)  │        │
│                   │           └──────────────┘      └──────────────┘        │
│  ┌─────────────┐  │                  │                     │                │
│  │ Dropbox/    │──┤                  │                     │                │
│  │ GDrive Sync │  │                  ▼                     ▼                │
│  └─────────────┘  │           ┌──────────────┐      ┌──────────────┐        │
│                   │           │              │      │              │        │
│  ┌─────────────┐  │           │   SCHEMA     │      │   ANALYTICS  │        │
│  │ API         │──┘           │   REGISTRY   │      │    ENGINE    │        │
│  │ Integration │              │              │      │   (DuckDB+)  │        │
│  └─────────────┘              └──────────────┘      └──────────────┘        │
│                                                                              │
│  ┌─────────────┐                                                            │
│  │ POS/ERP     │─── Direct DB Connection (Enterprise) ──────────────┐      │
│  │ Integration │                                                      │      │
│  └─────────────┘                                              ┌──────▼─────┐│
│                                                               │ ClickHouse ││
│                                                               │ (if needed)││
│                                                               └────────────┘│
└─────────────────────────────────────────────────────────────────────────────┘
```

### Smart Append Logic

```python
class IncrementalIngestion:
    
    def process_new_file(self, project: Project, file: UploadedFile) -> IngestionResult:
        
        # 1. Fingerprint
        file_hash = self.compute_hash(file)
        if self.is_duplicate(project, file_hash):
            return IngestionResult(status="skipped", reason="duplicate")
        
        # 2. Analyze structure
        structure = self.analyze_structure(file)
        
        # 3. Match against existing tables
        matches = self.find_matching_tables(project.schema_registry, structure)
        
        if len(matches) == 0:
            # New table type
            return self.create_new_table(project, file, structure)
        
        elif len(matches) == 1 and matches[0].confidence > 0.9:
            # Clear match - auto append
            return self.append_to_table(project, matches[0].table, file)
        
        else:
            # Ambiguous - ask user
            return IngestionResult(
                status="needs_confirmation",
                options=[
                    {"action": "append", "table": m.table, "confidence": m.confidence}
                    for m in matches
                ] + [{"action": "new_table", "suggested_name": structure.suggested_name}]
            )
    
    def append_to_table(self, project: Project, table: str, file: UploadedFile):
        # Detect date range in new file
        date_range = self.detect_date_range(file)
        
        # Check for overlaps
        existing_range = self.get_existing_range(project, table)
        
        if self.ranges_overlap(date_range, existing_range):
            # Potential duplicates - use upsert logic
            return self.upsert_with_dedup(project, table, file, date_range)
        else:
            # No overlap - simple append
            return self.simple_append(project, table, file)
```

### Data Source Lineage

Para clientes grandes que suben miles de archivos, es crítico saber de dónde viene cada dato:

```sql
-- Cada fila tiene metadata de origen
CREATE TABLE ventas (
    id INTEGER PRIMARY KEY,
    fecha DATE,
    monto DECIMAL,
    -- ... otras columnas ...
    
    -- Metadata de origen
    _source_file TEXT,      -- "Ventas_Marzo_2025.xlsx"
    _source_row INTEGER,    -- Fila 45 del archivo original
    _ingested_at TIMESTAMP, -- Cuándo se ingirió
    _batch_id TEXT          -- Para rollback si hay errores
);

-- Permite queries como:
-- "¿De qué archivo vino esta venta?"
-- "Muéstrame todos los datos del archivo X"
-- "Elimina todo lo que vino del archivo corrupto Y"
```

---

## 5. Model Abstraction Layer

### El Problema (Aplica a Cualquier Escala)

Los modelos evolucionan rápido. Necesitamos poder:
1. Cambiar modelos sin tocar código
2. A/B test nuevos modelos
3. Usar modelos diferentes por tier de cliente
4. Optimizar costo vs accuracy por caso de uso

### Config-Driven Model Selection

```yaml
# config/models.yaml

# Defaults por tier de query
text_to_sql:
  simple:
    primary: "gpt-5-mini"
    fallback: "gemini-3-flash"
    max_tokens: 1000
    temperature: 0.1
  complex:
    primary: "gemini-3-flash"
    fallback: "claude-sonnet-4-5"
    max_tokens: 2000
  analytical:
    primary: "claude-sonnet-4-5"
    max_tokens: 4000

discovery:
  structure_detection: "gpt-5-mini"
  semantic_analysis: "gpt-5-mini"
  vertical_detection: "gemini-3-flash"

# Overrides por tier de CLIENTE (no de query)
client_tier_overrides:
  micro:
    # Usar modelos más baratos, accuracy es menos crítica
    text_to_sql:
      simple:
        primary: "gpt-5-mini"
  enterprise:
    # Usar modelos más potentes, pueden pagar más
    text_to_sql:
      simple:
        primary: "gemini-3-flash"  # Más accuracy
      complex:
        primary: "claude-sonnet-4-5"

# Experimentos activos
experiments:
  - name: "test_llama4"
    model: "llama-4-70b-instruct"
    traffic_percentage: 5
    target_tiers: ["micro", "small"]
    metrics: ["accuracy", "latency", "cost"]
    
  - name: "test_gpt6_nano"
    model: "gpt-6-nano"  # Cuando salga
    traffic_percentage: 10
    target_use_cases: ["simple_queries"]
```

### Model Router Architecture

```typescript
class ModelRouter {
  
  async selectModel(request: QueryRequest): Promise<ModelSelection> {
    // 1. Determine query complexity
    const complexity = await this.classifyComplexity(request.question);
    
    // 2. Get client tier
    const clientTier = await this.getClientTier(request.projectId);
    
    // 3. Check if in experiment
    const experiment = this.checkExperimentEnrollment(request, clientTier);
    
    // 4. Get model config
    let modelConfig = this.getModelConfig(complexity, clientTier);
    
    // 5. Apply experiment override if enrolled
    if (experiment) {
      modelConfig = { ...modelConfig, primary: experiment.model };
    }
    
    // 6. Check rate limits / availability
    const available = await this.checkAvailability(modelConfig.primary);
    
    return {
      model: available ? modelConfig.primary : modelConfig.fallback,
      reason: available ? "primary" : "fallback",
      experiment: experiment?.name,
      config: modelConfig
    };
  }
}
```

### Cost & Performance Tracking

```typescript
interface ModelMetrics {
  // Por modelo
  model: string;
  
  // Métricas de uso
  totalQueries: number;
  queriesByComplexity: Record<'simple' | 'complex' | 'analytical', number>;
  queriesByClientTier: Record<ClientTier, number>;
  
  // Performance
  avgLatencyMs: number;
  p50LatencyMs: number;
  p95LatencyMs: number;
  p99LatencyMs: number;
  
  // Accuracy (basado en feedback)
  queriesWithFeedback: number;
  thumbsUp: number;
  thumbsDown: number;
  accuracyRate: number;  // thumbsUp / total
  
  // Costos
  totalInputTokens: number;
  totalOutputTokens: number;
  totalCostUsd: number;
  avgCostPerQuery: number;
  
  // Por día para trends
  dailyMetrics: DailyModelMetrics[];
}

// Dashboard para decidir qué modelos usar
// "GPT-5-mini tiene 92% accuracy pero Gemini-3-flash es 15% más barato con 90% accuracy"
```

---

## 6. Análisis Competitivo Actualizado

### Mapa del Mercado (Multi-Vertical SMB)

```
                    HORIZONTAL ←────────────────────────────→ VERTICAL
                         │                                        │
    ┌────────────────────┼────────────────────────────────────────┼───────────────┐
    │                    │                                        │               │
    │  ENTERPRISE        │                                        │               │
    │                    │   Tableau, Power BI, Looker            │ Salesforce    │
    │                    │   Sisense, ThoughtSpot                 │ SAP, Oracle   │
    │                    │                                        │               │
    ├────────────────────┼────────────────────────────────────────┼───────────────┤
    │                    │                                        │               │
    │  MID-MARKET        │   Metabase, Mode, Preset               │ Toast (F&B)   │
    │                    │   Zoho Analytics, Klipfolio            │ Lightspeed    │
    │                    │   Wren AI, Seek AI                     │ Zenoti (Spa)  │
    │                    │                                        │               │
    ├────────────────────┼────────────────────────────────────────┼───────────────┤
    │                    │                                        │               │
    │  SMB               │   Google Sheets + AI                   │ ┌───────────┐ │
    │                    │   Excel Copilot                        │ │ IAvoqado  │ │
    │                    │   Julius.ai                            │ │  Target   │ │
    │                    │                                        │ │  Zone     │ │
    │                    │                                        │ └───────────┘ │
    │                    │                                        │               │
    ├────────────────────┼────────────────────────────────────────┼───────────────┤
    │                    │                                        │               │
    │  MICRO             │   Excel manual                         │ Cuaderno 📓   │
    │                    │   Calculadora 🧮                        │ Nada          │
    │                    │                                        │               │
    └────────────────────┴────────────────────────────────────────┴───────────────┘
```

### Competidores por Categoría

#### Categoría 1: Text-to-SQL / Conversational BI (Global)

| Competidor | Modelo | Target | Fortaleza | Debilidad vs IAvoqado |
|------------|--------|--------|-----------|----------------------|
| **Wren AI** | Open source + Cloud | Mid-market, developers | Semantic layer robusto, dbt | Requiere data warehouse, no Excel |
| **Vanna.ai** | Open source + Enterprise | Data teams | Aprende con uso, flexible | Muy técnico para SMBs |
| **Seek AI** | SaaS Enterprise | Enterprises | Embedded BI, enterprise features | Muy caro para SMBs |
| **Julius.ai** | SaaS Consumer | Analysts, researchers | Puede hacer cualquier análisis | Lento, caro, inglés |
| **Text2SQL.ai** | SaaS | Developers | Simple, buen API | No maneja archivos crudos |

#### Categoría 2: BI Tradicional con AI Features

| Competidor | AI Features | Target | Fortaleza | Debilidad vs IAvoqado |
|------------|-------------|--------|-----------|----------------------|
| **Power BI + Copilot** | NL queries, insights | Enterprises | Integración Microsoft | Caro, complejo, requiere setup |
| **Tableau + Einstein** | NL queries, predictions | Enterprises | Visualizaciones | Muy caro, overkill para SMB |
| **Metabase** | Basic NL (beta) | Startups, SMBs | Open source, simple | No conversacional aún |
| **Zoho Analytics** | Zia (NL assistant) | SMBs | Affordable, integrado | No enfocado en LATAM |

#### Categoría 3: Verticales de Retail/Hospitality

| Competidor | Vertical | AI Features | Debilidad vs IAvoqado |
|------------|----------|-------------|----------------------|
| **Restaurant365** | Restaurantes US | Dashboards, reportes | $400+/mes, US only, no conversacional |
| **MarketMan** | Restaurantes | Inventario inteligente | Solo inventario, no BI completo |
| **Toast** | Restaurantes US | Analytics básico | US only, solo si usas Toast POS |
| **Lightspeed** | Retail/Hospitality | Reports avanzados | No conversacional, caro |
| **Zenoti** | Spas/Salones | Analytics | $200+/mes, muy específico |

#### Categoría 4: Herramientas Locales México

| Competidor | Tipo | AI | Debilidad vs IAvoqado |
|------------|------|-----|----------------------|
| **SoftRestaurant** | POS + Reports | ❌ | Reports estáticos, no conversacional |
| **Aspel** | ERP/Contabilidad | ❌ | Solo reportes predefinidos |
| **ContPAQ** | ERP/Contabilidad | ❌ | Nada de BI |
| **Bind ERP** | ERP Cloud | Básico | Reports limitados |

### Posicionamiento de IAvoqado

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│                        UNIQUE VALUE PROPOSITION                              │
│                                                                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                                                                      │   │
│   │   "El único BI conversacional que:                                  │   │
│   │                                                                      │   │
│   │    ✓ Acepta archivos Excel/CSV crudos (no requiere data warehouse) │   │
│   │    ✓ Entiende español mexicano y contexto de negocio local         │   │
│   │    ✓ Funciona para cualquier comercio (no solo restaurantes)       │   │
│   │    ✓ Escala desde 4 archivos hasta miles de bases de datos         │   │
│   │    ✓ Cuesta $29/mes, no $400+                                      │   │
│   │                                                                      │   │
│   │   Para el comerciante mexicano que quiere entender su negocio       │   │
│   │   sin contratar un analista de datos."                              │   │
│   │                                                                      │   │
│   └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 7. Pros y Cons del Enfoque (Actualizado)

### ✅ PROS

| Pro | Aplica a | Impacto |
|-----|----------|---------|
| **Acepta Excel crudo** | Todos | Elimina barrera de entrada |
| **Español nativo** | LATAM | Diferenciador vs competencia global |
| **Multi-vertical** | Todos | TAM más grande |
| **Discovery-First = Accuracy** | Todos | 90%+ vs 65% de competencia |
| **Arquitectura escalable** | Medianos/Grandes | Crece con el cliente |
| **Pricing accesible** | Micros/Pequeños | $29 vs $400+ |
| **Conocimiento vertical** | Todos | Preguntas y KPIs relevantes |
| **LLM-agnostic** | Todos | Future-proof |

### ❌ CONS

| Con | Aplica a | Mitigación |
|-----|----------|------------|
| **Onboarding requiere Discovery** | Todos | Hacer Discovery <2 min |
| **Limitado a SQL (mayormente)** | Power users | Tier 3 Python para casos avanzados |
| **Multi-vertical = menos profundidad** | Verticales específicas | Profundizar con el tiempo |
| **Dependencia de LLMs externos** | Todos | Fallbacks, posible modelo propio futuro |
| **Mercado México primero = escala limitada** | Growth | Expandir a LATAM después de PMF |
| **No real-time** | Cadenas grandes | Roadmap: integraciones directas |

### Trade-offs Clave

| Decisión | Elegimos | Sacrificamos | Razón |
|----------|----------|--------------|-------|
| **SQL vs Code Execution** | SQL primario | Flexibilidad total | 95% de queries son SQL-able, más rápido y barato |
| **Multi-vertical vs Vertical único** | Multi-vertical | Profundidad inicial | TAM más grande, horizontal con sabor vertical |
| **Excel-first vs DB-first** | Excel-first | Enterprise inmediato | SMBs son el mercado desatendido |
| **México-first vs Global** | México-first | Escala inmediata | Conocimiento local es moat |
| **Accuracy vs Speed-to-market** | Discovery-First | MVP más lento | La accuracy es crítica para confianza |

---

## 8. Pricing Actualizado

### Estructura de Tiers

| Tier | Precio | Target | Límites | Incluye |
|------|--------|--------|---------|---------|
| **Starter** | $29/mes | Micro negocios | 5 fuentes, 100K filas, 500 queries | 1 usuario, soporte email |
| **Profesional** | $99/mes | Pequeños negocios | 20 fuentes, 1M filas, 2K queries | 3 usuarios, soporte chat |
| **Business** | $249/mes | Medianos | 100 fuentes, 10M filas, 10K queries | 10 usuarios, API básico |
| **Enterprise** | Custom | Cadenas | Ilimitado | Usuarios ilimitados, API completo, SLA, integraciones |

### Unit Economics por Tier

| Métrica | Starter ($29) | Profesional ($99) | Business ($249) | Enterprise |
|---------|---------------|-------------------|-----------------|------------|
| **LLM cost/user** | $0.08 | $0.20 | $0.50 | $1.00 |
| **Infra cost/user** | $1.50 | $5.00 | $25.00 | $50-100 |
| **Total COGS** | $1.58 | $5.20 | $25.50 | ~$100 |
| **Gross Margin** | 94.5% | 94.7% | 89.8% | 80-90% |

### Add-ons

| Add-on | Precio | Descripción |
|--------|--------|-------------|
| **Usuarios extra** | $15/usuario/mes | Para planes con límite |
| **Queries extra** | $10/1000 queries | Si exceden límite |
| **Integraciones premium** | $50/integración/mes | POS directo, ERPs |
| **API access** | Incluido en Business+ | REST API |
| **White-label** | Custom | Para revendedores |

---

## 9. Roadmap Actualizado

### Fase 1: MVP Multi-Vertical (8 semanas)

**Objetivo**: Validar que Discovery-First funciona para múltiples verticales

| Semana | Entregable |
|--------|------------|
| 1-2 | Setup monorepo, auth, database |
| 3-4 | Discovery Engine básico (structure + schema) |
| 5-6 | Vertical detection + semantic discovery |
| 7 | Text-to-SQL + validation |
| 8 | Frontend + onboarding + 10 beta users (mix de verticales) |

**Success criteria**:
- 85% accuracy en queries simples
- Detecta vertical correctamente 90% del tiempo
- <3 minutos de onboarding
- 3 verticales funcionando (restaurante, retail, salón)

### Fase 2: Incremental Data + Scale (Semanas 9-14)

| Semana | Entregable |
|--------|------------|
| 9-10 | Re-upload pipeline (append, replace, dedup) |
| 11-12 | Standard tier (DuckDB server) para clientes grandes |
| 13-14 | 50 usuarios pagando, iterar basado en feedback |

### Fase 3: Integraciones + Growth (Semanas 15-24)

| Semana | Entregable |
|--------|------------|
| 15-18 | Integración con 2-3 POS mexicanos (SoftRestaurant, etc.) |
| 19-22 | Integración email forward (sube archivos por email) |
| 23-24 | API pública, primeros revendedores |

### Fase 4: Enterprise + LATAM (Meses 6-12)

- Enterprise tier con ClickHouse
- Expansión a Colombia, Argentina
- Integraciones con ERPs (Aspel, ContPAQ)
- Posible modelo propio fine-tuned

---

## 10. Riesgos Actualizados

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| **Discovery falla en vertical nuevo** | Media | Alto | Vertical detection con fallback a "general" |
| **Accuracy insuficiente** | Media | Crítico | Validation pipeline + feedback loop |
| **Excel Copilot mejora mucho** | Media | Alto | Moat en español + conocimiento vertical |
| **Cliente grande colapsa infra** | Baja | Alto | Auto-scaling a tiers superiores |
| **Competidor entra a México** | Media | Medio | First-mover + integraciones locales |
| **Precios de LLM suben** | Baja | Medio | Model abstraction, fallbacks, posible modelo propio |
| **Multi-vertical = jack of all trades** | Media | Medio | Profundizar verticales con más uso |

---

## Conclusión

IAvoqado como plataforma multi-vertical tiene un TAM significativamente más grande que el enfoque solo-restaurantes, pero requiere:

1. **Discovery Engine más inteligente** que detecte y se adapte a cualquier vertical
2. **Arquitectura que escale** desde el micro-negocio hasta la cadena
3. **Conocimiento vertical modular** que pueda profundizarse con el tiempo
4. **Pricing flexible** que capture valor desde $29 hasta enterprise

El moat principal sigue siendo:
- **Acepta Excel crudo** (nadie más lo hace bien)
- **Español + contexto mexicano** (nadie lo hace)
- **Discovery-First** (accuracy superior)
- **Precio accesible** ($29 vs $400+)

La complejidad adicional de multi-vertical es manejable si el Discovery Engine es suficientemente robusto para detectar y adaptarse a diferentes tipos de negocios.