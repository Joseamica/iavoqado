import { createClient, type Client } from "@libsql/client";

let db: Client | null = null;

export function getDb(): Client {
  if (!db) {
    const url = process.env.TURSO_DATABASE_URL;
    const authToken = process.env.TURSO_AUTH_TOKEN;

    if (!url) {
      throw new Error("TURSO_DATABASE_URL is not set");
    }

    db = createClient({
      url,
      authToken,
    });
  }

  return db;
}

export async function initDb(): Promise<void> {
  const client = getDb();

  // Create tables if they don't exist
  const migrations = [
    `CREATE TABLE IF NOT EXISTS projects (
      id TEXT PRIMARY KEY,
      name TEXT NOT NULL,
      vertical TEXT DEFAULT 'restaurant',
      vertical_confidence REAL,
      status TEXT DEFAULT 'onboarding',
      schema_registry JSON,
      business_context JSON,
      parquet_base_url TEXT,
      created_at INTEGER DEFAULT (unixepoch())
    )`,

    `CREATE TABLE IF NOT EXISTS data_sources (
      id TEXT PRIMARY KEY,
      project_id TEXT NOT NULL REFERENCES projects(id),
      original_filename TEXT NOT NULL,
      file_type TEXT NOT NULL,
      storage_path TEXT,
      parquet_path TEXT,
      has_data_tables INTEGER DEFAULT 0,
      has_context INTEGER DEFAULT 0,
      tables_extracted JSON,
      entities_extracted JSON,
      status TEXT DEFAULT 'pending',
      created_at INTEGER DEFAULT (unixepoch()),
      -- Fingerprinting columns (FASE 1.9)
      file_hash TEXT,
      file_size INTEGER,
      structure_hash TEXT,
      date_range_start TEXT,
      date_range_end TEXT,
      action_taken TEXT,
      target_table TEXT,
      needs_confirmation INTEGER DEFAULT 0,
      confirmation_options JSON
    )`,

    `CREATE TABLE IF NOT EXISTS context_chunks (
      id TEXT PRIMARY KEY,
      project_id TEXT NOT NULL,
      data_source_id TEXT NOT NULL,
      content TEXT NOT NULL,
      chunk_index INTEGER NOT NULL,
      source_type TEXT,
      embedding F32_BLOB(1536),
      created_at INTEGER DEFAULT (unixepoch())
    )`,

    `CREATE TABLE IF NOT EXISTS onboarding_questions (
      id TEXT PRIMARY KEY,
      project_id TEXT NOT NULL,
      question TEXT NOT NULL,
      question_type TEXT NOT NULL,
      context JSON,
      answer TEXT,
      answered_at INTEGER,
      created_at INTEGER DEFAULT (unixepoch())
    )`,

    `CREATE TABLE IF NOT EXISTS conversations (
      id TEXT PRIMARY KEY,
      project_id TEXT NOT NULL,
      created_at INTEGER DEFAULT (unixepoch())
    )`,

    `CREATE TABLE IF NOT EXISTS messages (
      id TEXT PRIMARY KEY,
      conversation_id TEXT NOT NULL REFERENCES conversations(id),
      role TEXT NOT NULL,
      content TEXT NOT NULL,
      metadata JSON,
      created_at INTEGER DEFAULT (unixepoch())
    )`,

    `CREATE TABLE IF NOT EXISTS queries (
      id TEXT PRIMARY KEY,
      project_id TEXT NOT NULL,
      conversation_id TEXT,
      user_question TEXT NOT NULL,
      question_type TEXT,
      agent_plan JSON,
      execution_steps JSON,
      generated_sql TEXT,
      result JSON,
      model_used TEXT,
      tokens_input INTEGER,
      tokens_output INTEGER,
      latency_ms INTEGER,
      created_at INTEGER DEFAULT (unixepoch())
    )`,
  ];

  for (const sql of migrations) {
    await client.execute(sql);
  }

  // Add fingerprinting columns to existing data_sources table (FASE 1.9)
  const alterTableMigrations = [
    `ALTER TABLE data_sources ADD COLUMN file_hash TEXT`,
    `ALTER TABLE data_sources ADD COLUMN file_size INTEGER`,
    `ALTER TABLE data_sources ADD COLUMN structure_hash TEXT`,
    `ALTER TABLE data_sources ADD COLUMN date_range_start TEXT`,
    `ALTER TABLE data_sources ADD COLUMN date_range_end TEXT`,
    `ALTER TABLE data_sources ADD COLUMN action_taken TEXT`,
    `ALTER TABLE data_sources ADD COLUMN target_table TEXT`,
    `ALTER TABLE data_sources ADD COLUMN needs_confirmation INTEGER DEFAULT 0`,
    `ALTER TABLE data_sources ADD COLUMN confirmation_options JSON`,
  ];

  for (const sql of alterTableMigrations) {
    try {
      await client.execute(sql);
      console.log("Migration applied:", sql.substring(0, 60) + "...");
    } catch (error: any) {
      // Column might already exist, that's ok
      if (error?.message?.includes("duplicate column")) {
        console.log("Column already exists, skipping:", sql.substring(0, 50));
      } else {
        console.log("Migration skipped (may already exist):", sql.substring(0, 50));
      }
    }
  }

  // Create indexes
  const indexes = [
    `CREATE INDEX IF NOT EXISTS idx_data_sources_project ON data_sources(project_id)`,
    `CREATE INDEX IF NOT EXISTS idx_data_sources_file_hash ON data_sources(file_hash)`,
    `CREATE INDEX IF NOT EXISTS idx_context_chunks_project ON context_chunks(project_id)`,
    `CREATE INDEX IF NOT EXISTS idx_onboarding_project ON onboarding_questions(project_id)`,
    `CREATE INDEX IF NOT EXISTS idx_conversations_project ON conversations(project_id)`,
    `CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id)`,
    `CREATE INDEX IF NOT EXISTS idx_queries_project ON queries(project_id)`,
  ];

  for (const sql of indexes) {
    try {
      await client.execute(sql);
    } catch (error) {
      // Index might already exist
      console.log("Index creation skipped:", sql);
    }
  }

  console.log("Database initialized");
}
