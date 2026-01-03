/**
 * IAvoqado Shared Types
 * Types shared between api-gateway, analytics-engine, and web
 */

// Project statuses
export type ProjectStatus = "onboarding" | "processing" | "ready" | "error";

// Business verticals
export type Vertical = "restaurant" | "retail" | "services" | "generic";

// File types supported
export type FileType =
  | "excel"
  | "csv"
  | "pdf"
  | "word"
  | "image"
  | "text"
  | "unknown";

// Data source processing status
export type DataSourceStatus =
  | "pending"
  | "processing"
  | "parsed"
  | "discovered"
  | "ready"
  | "error";

// Question types for onboarding
export type QuestionType =
  | "column_confirmation"
  | "entity_match"
  | "relationship"
  | "duplicate_file"
  | "missing_data"
  | "custom";

// Query types for agent
export type QueryType =
  | "lookup"
  | "aggregation"
  | "comparison"
  | "trend"
  | "anomaly"
  | "causal"
  | "entity"
  | "prediction"
  | "recommendation"
  | "knowledge"
  | "hybrid";

// Message roles
export type MessageRole = "user" | "assistant" | "system";

// API Response types
export interface ApiResponse<T> {
  data?: T;
  error?: string;
  status: number;
}

// Query response from agent
export interface QueryResponse {
  answer: string;
  questionType?: QueryType;
  agentPlan?: AgentPlan;
  executionSteps?: ExecutionStep[];
  generatedSql?: string;
  result?: Record<string, unknown>;
  sources?: Source[];
  modelUsed?: string;
  tokensInput?: number;
  tokensOutput?: number;
  latencyMs?: number;
}

// Agent planning
export interface AgentPlan {
  goal: string;
  entities: string[];
  claims: string[];
  steps: PlanStep[];
}

export interface PlanStep {
  id: string;
  action: "sql" | "knowledge" | "stats" | "reason";
  description: string;
  dependsOn?: string[];
}

// Execution step result
export interface ExecutionStep {
  stepId: string;
  tool: string;
  input: Record<string, unknown>;
  output: Record<string, unknown>;
  durationMs: number;
}

// Source reference
export interface Source {
  type: "sql" | "document" | "entity";
  reference: string;
  content?: string;
}

// Discovery result
export interface DiscoveryResult {
  vertical: Vertical;
  verticalConfidence: number;
  schema: SchemaRegistry;
  entities: ExtractedEntity[];
  relationships: Relationship[];
  questions: OnboardingQuestion[];
}

// Schema registry
export interface SchemaRegistry {
  tables: TableSchema[];
  version: number;
}

export interface TableSchema {
  name: string;
  displayName: string;
  columns: ColumnSchema[];
  rowCount?: number;
  source: string; // data_source_id
}

export interface ColumnSchema {
  name: string;
  displayName: string;
  type: "text" | "number" | "date" | "boolean" | "json";
  nullable: boolean;
  isPrimaryKey?: boolean;
  isForeignKey?: boolean;
  referencesTable?: string;
  referencesColumn?: string;
}

// Extracted entities
export interface ExtractedEntity {
  id: string;
  type: "supplier" | "customer" | "employee" | "product" | "recipe" | "rule";
  name: string;
  attributes: Record<string, unknown>;
  sourceDataSourceId: string;
  confidence: number;
}

// Relationships
export interface Relationship {
  sourceTable: string;
  sourceColumn: string;
  targetTable: string;
  targetColumn: string;
  type: "one_to_one" | "one_to_many" | "many_to_many";
  confidence: number;
}

// Onboarding question
export interface OnboardingQuestion {
  id: string;
  type: QuestionType;
  question: string;
  context: Record<string, unknown>;
  options?: string[];
  answer?: string;
}
