# IAvoqado - Contexto Ejecutivo

## Qué Es

**IAvoqado** es un **AI Business Agent** para comercios mexicanos. No es un dashboard ni un chatbot simple - es un analista de negocio virtual que entiende TODO sobre tu empresa y responde preguntas complejas.

```
Usuario: "Ana mi mejor clienta dejó de venir, ¿por qué?"

IAvoqado: "Ana García es tu mejor clienta - $47,200 desde 2021, venía cada 4 días.
          Su última visita fue hace 43 días. Encontré:
          
          📊 El 15 de noviembre subiste precios 15%
          👤 Roberto, su mesero habitual, renunció el 20 de noviembre
          📍 Abriste sucursal en Polanco el 1 de dic - Ana vive en Polanco
          
          ¿Quieres que te prepare un mensaje para contactarla?"
```

---

## El Problema

Los comercios mexicanos tienen datos en todos lados pero no pueden usarlos:

| Lo que tienen | El problema |
|---------------|-------------|
| Excel de ventas | No saben hacer fórmulas complejas |
| SoftRestaurant/Aspel | Reportes predefinidos, no personalizables |
| Contratos en Word/PDF | Olvidados en carpetas |
| Conocimiento en la cabeza | Se pierde cuando alguien se va |

**Resultado**: Toman decisiones a ciegas o pagan $15,000+/mes por un analista.

---

## La Solución

IAvoqado se convierte en el **"segundo cerebro"** del negocio:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│   Usuario sube TODO                     IAvoqado entiende TODO              │
│   ───────────────────                   ────────────────────────            │
│                                                                              │
│   📊 Excel de ventas          →         Tablas relacionadas                 │
│   📊 CSV de inventario        →         en base de datos                    │
│   📄 Contratos con proveedores →        optimizada                          │
│   📄 Manual de empleados      →                                             │
│   📄 Recetas / Procedimientos →         + Conocimiento indexado             │
│   🖼️ Fotos de tickets        →         para búsqueda semántica            │
│   📄 Cualquier documento      →                                             │
│                                                                              │
│   ─────────────────────────────────────────────────────────────────────     │
│                                                                              │
│   Preguntas que puede responder:                                            │
│                                                                              │
│   DATOS         "¿Cuánto vendí ayer?"                                       │
│   TENDENCIAS    "¿Mis ventas están subiendo o bajando?"                     │
│   ANOMALÍAS     "¿Por qué el martes vendí menos?"                           │
│   CAUSALIDAD    "¿Por qué Ana dejó de venir?"                               │
│   CONOCIMIENTO  "¿Qué dice mi contrato con Coca-Cola?"                      │
│   CÁLCULOS      "¿Cuánto me cuesta hacer un taco al pastor?"                │
│   PREDICCIÓN    "¿Cuánto voy a vender este mes?"                            │
│   RECOMENDACIÓN "¿Debería subir los precios?"                               │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Cómo Funciona

### 1. Business Discovery (Una vez)

Usuario sube todos sus archivos. IAvoqado:
- Detecta qué tipo de negocio es (restaurante, retail, etc.)
- Extrae datos estructurados → Base de datos (DuckDB)
- Extrae conocimiento de documentos → Vector DB para búsqueda
- Identifica entidades (clientes, proveedores, empleados)
- Encuentra relaciones entre todo
- Hace preguntas para confirmar/completar

### 2. AI Agent (Cada pregunta)

No es Text-to-SQL simple. Es un agente que:
1. **Entiende** la pregunta (qué realmente quiere saber)
2. **Planea** los pasos necesarios
3. **Ejecuta** múltiples queries y búsquedas
4. **Razona** sobre los resultados
5. **Sintetiza** una respuesta útil con recomendaciones

---

## Arquitectura

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         AI BUSINESS AGENT                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│                        ┌─────────────────────┐                              │
│                        │    AGENT CORE       │                              │
│                        │    (LLM + Reasoning)│                              │
│                        └──────────┬──────────┘                              │
│                                   │                                          │
│              ┌────────────────────┼────────────────────┐                    │
│              │                    │                    │                    │
│              ▼                    ▼                    ▼                    │
│   ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐           │
│   │    SQL Tool      │ │  Knowledge Tool  │ │   Stats Tool     │           │
│   │                  │ │                  │ │                  │           │
│   │  Queries sobre   │ │  Búsqueda en     │ │  Tendencias,     │           │
│   │  datos duros     │ │  documentos      │ │  anomalías,      │           │
│   │                  │ │                  │ │  predicciones    │           │
│   └────────┬─────────┘ └────────┬─────────┘ └────────┬─────────┘           │
│            │                    │                    │                      │
│            ▼                    ▼                    ▼                      │
│   ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐           │
│   │     DuckDB       │ │    Vector DB     │ │   Business       │           │
│   │   (Datos)        │ │  (Conocimiento)  │ │   Context        │           │
│   └──────────────────┘ └──────────────────┘ └──────────────────┘           │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Fuentes de Datos

| Fase | Fuente | Cómo conecta |
|------|--------|--------------|
| **Fase 1** | Archivos (Excel, CSV, PDF, Word, imágenes, TXT) | Upload directo |
| **Fase 2A** | BD en la nube (MySQL, PostgreSQL) | URL de conexión |
| **Fase 2B** | BD locales (SoftRestaurant, Aspel) | Agent instalado |
| **Fase 3** | APIs (Shopify, integraciones) | OAuth |

---

## Diferenciadores

| vs Competencia | IAvoqado |
|----------------|----------|
| Julius.ai | Solo datos, inglés, lento | Datos + Conocimiento, español, rápido |
| Power BI | Requiere saber usarlo | Conversacional, sin curva |
| ChatGPT | No conoce TU negocio | Entiende todo tu contexto |
| Analista humano | $15,000+/mes | $29-299/mes |

---

## Mercado

- **Target**: Comercios mexicanos (restaurantes, retail, servicios)
- **Tamaño**: 4.9M PyMEs en México
- **Precio**: $29-299/mes según volumen
- **Canal**: Cross-sell desde Avoqado TPV + directo

---

## Documentos Relacionados

| Documento | Contenido |
|-----------|-----------|
| `TECHNICAL-SPEC-v2.md` | Arquitectura técnica completa |
| `PLAN-NEGOCIO.md` | Modelo de negocio, competencia, financieros |
| `CLAUDE-CODE-CONTEXT.md` | Contexto para desarrollo con Claude Code |