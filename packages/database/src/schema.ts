import { sqliteTable, text, integer, real, blob } from "drizzle-orm/sqlite-core";
import { sql } from "drizzle-orm";

// Projects - main entity for each business
export const projects = sqliteTable("projects", {
  id: text("id").primaryKey(),
  name: text("name").notNull(),
  vertical: text("vertical").default("restaurant"),
  verticalConfidence: real("vertical_confidence"),
  status: text("status").default("onboarding"),
  schemaRegistry: text("schema_registry", { mode: "json" }),
  businessContext: text("business_context", { mode: "json" }),
  parquetBaseUrl: text("parquet_base_url"),
  createdAt: integer("created_at", { mode: "timestamp" }).default(
    sql`(unixepoch())`
  ),
});

// Data Sources - uploaded files
export const dataSources = sqliteTable("data_sources", {
  id: text("id").primaryKey(),
  projectId: text("project_id")
    .notNull()
    .references(() => projects.id),
  originalFilename: text("original_filename").notNull(),
  fileType: text("file_type").notNull(),
  storagePath: text("storage_path"),
  parquetPath: text("parquet_path"),
  hasDataTables: integer("has_data_tables", { mode: "boolean" }).default(false),
  hasContext: integer("has_context", { mode: "boolean" }).default(false),
  tablesExtracted: text("tables_extracted", { mode: "json" }),
  entitiesExtracted: text("entities_extracted", { mode: "json" }),
  status: text("status").default("pending"),
  // Phase 1B: Extended metadata
  textContent: text("text_content"),
  metadata: text("metadata", { mode: "json" }),
  // Incremental ingestion fields
  fileHash: text("file_hash"),
  fileSize: integer("file_size"),
  structureHash: text("structure_hash"),
  dateRangeStart: text("date_range_start"),
  dateRangeEnd: text("date_range_end"),
  actionTaken: text("action_taken"),
  targetTable: text("target_table"),
  needsConfirmation: integer("needs_confirmation", { mode: "boolean" }).default(false),
  confirmationOptions: text("confirmation_options", { mode: "json" }),
  createdAt: integer("created_at", { mode: "timestamp" }).default(
    sql`(unixepoch())`
  ),
});

// Context Chunks - text chunks for RAG with embeddings
export const contextChunks = sqliteTable("context_chunks", {
  id: text("id").primaryKey(),
  projectId: text("project_id").notNull(),
  dataSourceId: text("data_source_id").notNull(),
  content: text("content").notNull(),
  chunkIndex: integer("chunk_index").notNull(),
  sourceType: text("source_type"),
  // Turso Vector - F32_BLOB for 1536 dimensions
  embedding: blob("embedding"),
  createdAt: integer("created_at", { mode: "timestamp" }).default(
    sql`(unixepoch())`
  ),
});

// Onboarding Questions - questions for user confirmation
export const onboardingQuestions = sqliteTable("onboarding_questions", {
  id: text("id").primaryKey(),
  projectId: text("project_id").notNull(),
  question: text("question").notNull(),
  questionType: text("question_type").notNull(),
  context: text("context", { mode: "json" }),
  answer: text("answer"),
  answeredAt: integer("answered_at", { mode: "timestamp" }),
  createdAt: integer("created_at", { mode: "timestamp" }).default(
    sql`(unixepoch())`
  ),
});

// Conversations - chat sessions
export const conversations = sqliteTable("conversations", {
  id: text("id").primaryKey(),
  projectId: text("project_id").notNull(),
  createdAt: integer("created_at", { mode: "timestamp" }).default(
    sql`(unixepoch())`
  ),
});

// Messages - individual messages in conversations
export const messages = sqliteTable("messages", {
  id: text("id").primaryKey(),
  conversationId: text("conversation_id")
    .notNull()
    .references(() => conversations.id),
  role: text("role").notNull(), // 'user' | 'assistant'
  content: text("content").notNull(),
  metadata: text("metadata", { mode: "json" }),
  createdAt: integer("created_at", { mode: "timestamp" }).default(
    sql`(unixepoch())`
  ),
});

// Queries - logging for agent queries
export const queries = sqliteTable("queries", {
  id: text("id").primaryKey(),
  projectId: text("project_id").notNull(),
  conversationId: text("conversation_id"),
  userQuestion: text("user_question").notNull(),
  questionType: text("question_type"),
  agentPlan: text("agent_plan", { mode: "json" }),
  executionSteps: text("execution_steps", { mode: "json" }),
  generatedSql: text("generated_sql"),
  result: text("result", { mode: "json" }),
  modelUsed: text("model_used"),
  tokensInput: integer("tokens_input"),
  tokensOutput: integer("tokens_output"),
  latencyMs: integer("latency_ms"),
  createdAt: integer("created_at", { mode: "timestamp" }).default(
    sql`(unixepoch())`
  ),
});

// Type exports
export type Project = typeof projects.$inferSelect;
export type NewProject = typeof projects.$inferInsert;
export type DataSource = typeof dataSources.$inferSelect;
export type NewDataSource = typeof dataSources.$inferInsert;
export type ContextChunk = typeof contextChunks.$inferSelect;
export type NewContextChunk = typeof contextChunks.$inferInsert;
export type OnboardingQuestion = typeof onboardingQuestions.$inferSelect;
export type NewOnboardingQuestion = typeof onboardingQuestions.$inferInsert;
export type Conversation = typeof conversations.$inferSelect;
export type NewConversation = typeof conversations.$inferInsert;
export type Message = typeof messages.$inferSelect;
export type NewMessage = typeof messages.$inferInsert;
export type Query = typeof queries.$inferSelect;
export type NewQuery = typeof queries.$inferInsert;
