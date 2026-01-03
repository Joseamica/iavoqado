const ANALYTICS_URL = process.env.ANALYTICS_ENGINE_URL || "http://localhost:8000";

interface QueryResult {
  answer: string;
  question_type?: string;
  agent_plan?: object;
  execution_steps?: object[];
  generated_sql?: string;
  result?: object;
  sources?: object[];
  model_used?: string;
  tokens_input?: number;
  tokens_output?: number;
}

interface DiscoveryResult {
  vertical: string;
  vertical_confidence: number;
  schema: object;
  entities: object[];
  relationships: object[];
  questions: object[];
}

// Send files to analytics engine for processing
export async function sendToAnalytics(
  projectId: string,
  dataSourceIds: string[]
): Promise<void> {
  const response = await fetch(`${ANALYTICS_URL}/api/discovery/process`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      project_id: projectId,
      data_source_ids: dataSourceIds,
    }),
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`Analytics processing failed: ${error}`);
  }
}

// Query the AI agent
export async function queryAnalytics(
  projectId: string,
  question: string,
  conversationId?: string
): Promise<QueryResult> {
  const response = await fetch(`${ANALYTICS_URL}/api/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      project_id: projectId,
      question,
      conversation_id: conversationId,
    }),
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`Query failed: ${error}`);
  }

  return response.json() as Promise<QueryResult>;
}

// Get discovery status
export async function getDiscoveryStatus(projectId: string): Promise<{
  status: string;
  progress: number;
  result?: DiscoveryResult;
}> {
  const response = await fetch(
    `${ANALYTICS_URL}/api/discovery/status/${projectId}`
  );

  if (!response.ok) {
    throw new Error("Failed to get discovery status");
  }

  return response.json() as Promise<{
    status: string;
    progress: number;
    result?: DiscoveryResult;
  }>;
}

// Trigger schema building after onboarding
export async function buildStores(projectId: string): Promise<void> {
  const response = await fetch(`${ANALYTICS_URL}/api/discovery/build`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ project_id: projectId }),
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`Build stores failed: ${error}`);
  }
}

// === Incremental Ingestion (FASE 1.9) ===

interface UploadOption {
  action: string;
  table: string;
  confidence: number;
  description: string;
  matching_columns?: number;
  missing_columns?: string[];
}

interface IncrementalResult {
  status: "processed" | "skipped" | "needs_confirmation" | "error";
  action?: "append" | "replace" | "new_table";
  table?: string;
  rows_affected?: number;
  message: string;
  options?: UploadOption[];
}

interface FileToProcess {
  id: string;
  filename: string;
  type: string;
  storagePath: string;
}

// Process a single file for incremental ingestion
async function processSingleFile(
  projectId: string,
  file: FileToProcess
): Promise<IncrementalResult & { dataSourceId: string; filename: string }> {
  try {
    const response = await fetch(
      `${ANALYTICS_URL}/api/ingestion/process-incremental`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          project_id: projectId,
          data_source_id: file.id,
          storage_path: file.storagePath,
          filename: file.filename,
          file_type: file.type,
        }),
      }
    );

    if (!response.ok) {
      return {
        status: "error",
        message: `Error processing ${file.filename}: ${await response.text()}`,
        dataSourceId: file.id,
        filename: file.filename,
      };
    }

    const result = (await response.json()) as IncrementalResult;
    return {
      ...result,
      dataSourceId: file.id,
      filename: file.filename,
    };
  } catch (error) {
    return {
      status: "error",
      message: `Error processing ${file.filename}: ${error}`,
      dataSourceId: file.id,
      filename: file.filename,
    };
  }
}

// Process files in batches with concurrency limit
async function processBatch<T, R>(
  items: T[],
  processor: (item: T) => Promise<R>,
  concurrencyLimit: number = 5
): Promise<R[]> {
  const results: R[] = [];

  for (let i = 0; i < items.length; i += concurrencyLimit) {
    const batch = items.slice(i, i + concurrencyLimit);
    const batchResults = await Promise.allSettled(batch.map(processor));

    for (const result of batchResults) {
      if (result.status === "fulfilled") {
        results.push(result.value);
      }
    }
  }

  return results;
}

// Process files for incremental ingestion (parallel with concurrency limit)
export async function processIncremental(
  projectId: string,
  files: FileToProcess[]
): Promise<(IncrementalResult & { dataSourceId: string; filename: string })[]> {
  // Process up to 5 files concurrently
  return processBatch(
    files,
    (file) => processSingleFile(projectId, file),
    5
  );
}

// Confirm action for ambiguous upload
export async function confirmUploadAction(
  projectId: string,
  dataSourceId: string,
  action: "append" | "replace" | "new_table",
  targetTable?: string
): Promise<IncrementalResult> {
  const response = await fetch(`${ANALYTICS_URL}/api/ingestion/confirm-action`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      project_id: projectId,
      data_source_id: dataSourceId,
      action,
      target_table: targetTable,
    }),
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`Confirm action failed: ${error}`);
  }

  return response.json() as Promise<IncrementalResult>;
}
