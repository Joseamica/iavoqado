import { Hono } from "hono";
import { zValidator } from "@hono/zod-validator";
import { z } from "zod";
import { getDb } from "../services/database";
import { uploadToR2 } from "../services/storage";
import {
  sendToAnalytics,
  queryAnalytics,
  processIncremental,
  confirmUploadAction,
} from "../services/analytics";
import { nanoid } from "../lib/utils";

export const projects = new Hono();

const createProjectSchema = z.object({
  name: z.string().min(1).max(255),
});

// List all projects
projects.get("/", async (c) => {
  const db = getDb();
  const result = await db.execute(
    "SELECT * FROM projects ORDER BY created_at DESC"
  );
  return c.json({ projects: result.rows });
});

// Get single project
projects.get("/:id", async (c) => {
  const id = c.req.param("id");
  const db = getDb();
  const result = await db.execute({
    sql: "SELECT * FROM projects WHERE id = ?",
    args: [id],
  });

  if (result.rows.length === 0) {
    return c.json({ error: "Project not found" }, 404);
  }

  return c.json({ project: result.rows[0] });
});

// Create project
projects.post("/", zValidator("json", createProjectSchema), async (c) => {
  const { name } = c.req.valid("json");
  const id = nanoid();
  const db = getDb();

  await db.execute({
    sql: `INSERT INTO projects (id, name, status) VALUES (?, ?, 'onboarding')`,
    args: [id, name],
  });

  const result = await db.execute({
    sql: "SELECT * FROM projects WHERE id = ?",
    args: [id],
  });

  return c.json({ project: result.rows[0] }, 201);
});

// Update project
projects.patch("/:id", async (c) => {
  const id = c.req.param("id");
  const body = await c.req.json();
  const db = getDb();

  // Build dynamic update query
  const updates: string[] = [];
  const args: any[] = [];

  if (body.name) {
    updates.push("name = ?");
    args.push(body.name);
  }
  if (body.status) {
    updates.push("status = ?");
    args.push(body.status);
  }
  if (body.schema_registry) {
    updates.push("schema_registry = ?");
    args.push(JSON.stringify(body.schema_registry));
  }
  if (body.business_context) {
    updates.push("business_context = ?");
    args.push(JSON.stringify(body.business_context));
  }

  if (updates.length === 0) {
    return c.json({ error: "No fields to update" }, 400);
  }

  args.push(id);
  await db.execute({
    sql: `UPDATE projects SET ${updates.join(", ")} WHERE id = ?`,
    args,
  });

  const result = await db.execute({
    sql: "SELECT * FROM projects WHERE id = ?",
    args: [id],
  });

  return c.json({ project: result.rows[0] });
});

// Get data sources for a project
projects.get("/:id/data-sources", async (c) => {
  const projectId = c.req.param("id");
  const db = getDb();

  const result = await db.execute({
    sql: `SELECT id, original_filename, file_type, status, tables_extracted,
          entities_extracted, has_data_tables, has_context, created_at
          FROM data_sources WHERE project_id = ? ORDER BY created_at DESC`,
    args: [projectId],
  });

  return c.json({ dataSources: result.rows });
});

// Constants for scalability
const MAX_CONCURRENT_UPLOADS = 10;
const LARGE_UPLOAD_THRESHOLD = 10; // files
const LARGE_SIZE_THRESHOLD = 50 * 1024 * 1024; // 50MB total

// Upload files to a project (with incremental support - FASE 1.9)
projects.post("/:id/upload", async (c) => {
  const projectId = c.req.param("id");
  const db = getDb();

  // Verify project exists and get status
  const projectResult = await db.execute({
    sql: "SELECT * FROM projects WHERE id = ?",
    args: [projectId],
  });

  if (projectResult.rows.length === 0) {
    return c.json({ error: "Project not found" }, 404);
  }

  const project = projectResult.rows[0] as unknown as { status: string };
  const isFirstUpload = project.status === "onboarding";

  // Parse multipart form data
  const formData = await c.req.formData();
  const files = formData.getAll("files") as File[];

  if (files.length === 0) {
    return c.json({ error: "No files provided" }, 400);
  }

  // Calculate total size for async mode decision
  const totalSize = files.reduce((sum, f) => sum + f.size, 0);
  const isLargeUpload = files.length > LARGE_UPLOAD_THRESHOLD || totalSize > LARGE_SIZE_THRESHOLD;

  // Prepare file metadata
  const fileMetadata = files.map((file) => ({
    file,
    id: nanoid(),
    fileType: getFileType(file.name),
    storagePath: `projects/${projectId}/sources/${nanoid()}/${file.name}`,
    fileSize: file.size,
  }));

  // Upload files to R2 in parallel (with concurrency limit)
  const uploadBatches = [];
  for (let i = 0; i < fileMetadata.length; i += MAX_CONCURRENT_UPLOADS) {
    const batch = fileMetadata.slice(i, i + MAX_CONCURRENT_UPLOADS);
    const batchPromises = batch.map(async (meta) => {
      await uploadToR2(meta.storagePath, meta.file);
      return meta;
    });
    const results = await Promise.allSettled(batchPromises);
    uploadBatches.push(...results.filter(r => r.status === "fulfilled").map(r => (r as PromiseFulfilledResult<typeof fileMetadata[0]>).value));
  }

  // Insert DB records in batch (parallel)
  const dbInsertPromises = uploadBatches.map((meta) =>
    db.execute({
      sql: `INSERT INTO data_sources (id, project_id, original_filename, file_type, storage_path, file_size, status)
            VALUES (?, ?, ?, ?, ?, ?, 'pending')`,
      args: [meta.id, projectId, meta.file.name, meta.fileType, meta.storagePath, meta.fileSize],
    })
  );
  await Promise.allSettled(dbInsertPromises);

  const uploadedFiles = uploadBatches.map((meta) => ({
    id: meta.id,
    filename: meta.file.name,
    type: meta.fileType,
    size: meta.fileSize,
    status: "pending",
    storagePath: meta.storagePath,
  }));

  // Determine processing mode
  if (isFirstUpload) {
    // First upload - use standard discovery flow (async)
    sendToAnalytics(
      projectId,
      uploadedFiles.map((f) => f.id)
    ).catch(console.error);

    return c.json({
      message: `${files.length} file(s) uploaded`,
      files: uploadedFiles,
      mode: "discovery",
      async: true,
    });
  } else {
    // Re-upload - use incremental flow
    if (isLargeUpload) {
      // Large upload - process async, return immediately
      processIncremental(projectId, uploadedFiles).catch(console.error);

      return c.json({
        message: `${files.length} file(s) queued for processing`,
        files: uploadedFiles.map((f) => ({ ...f, status: "processing" })),
        mode: "incremental",
        async: true,
      });
    }

    try {
      const results = await processIncremental(projectId, uploadedFiles);

      return c.json({
        message: `${files.length} file(s) processed`,
        files: results,
        mode: "incremental",
        async: false,
      });
    } catch (error) {
      console.error("Incremental processing error:", error);
      // Fallback to discovery flow
      sendToAnalytics(
        projectId,
        uploadedFiles.map((f) => f.id)
      ).catch(console.error);

      return c.json({
        message: `${files.length} file(s) uploaded (fallback to discovery)`,
        files: uploadedFiles,
        mode: "discovery",
        async: true,
      });
    }
  }
});

// Confirm action for ambiguous uploads (FASE 1.9)
const confirmUploadSchema = z.object({
  action: z.enum(["append", "replace", "new_table"]),
  targetTable: z.string().optional(),
});

projects.post(
  "/:id/upload/:sourceId/confirm",
  zValidator("json", confirmUploadSchema),
  async (c) => {
    const projectId = c.req.param("id");
    const sourceId = c.req.param("sourceId");
    const { action, targetTable } = c.req.valid("json");

    try {
      const result = await confirmUploadAction(
        projectId,
        sourceId,
        action,
        targetTable
      );
      return c.json(result);
    } catch (error) {
      console.error("Confirm upload error:", error);
      return c.json({ error: String(error) }, 500);
    }
  }
);

// Delete a project
projects.delete("/:id", async (c) => {
  const id = c.req.param("id");
  const db = getDb();

  // Delete related data first
  await db.execute({ sql: "DELETE FROM messages WHERE conversation_id IN (SELECT id FROM conversations WHERE project_id = ?)", args: [id] });
  await db.execute({ sql: "DELETE FROM conversations WHERE project_id = ?", args: [id] });
  await db.execute({ sql: "DELETE FROM data_sources WHERE project_id = ?", args: [id] });
  await db.execute({ sql: "DELETE FROM projects WHERE id = ?", args: [id] });

  return c.json({ success: true, message: "Project deleted" });
});

// Delete a data source (file)
projects.delete("/:id/data-sources/:sourceId", async (c) => {
  const projectId = c.req.param("id");
  const sourceId = c.req.param("sourceId");
  const db = getDb();

  await db.execute({
    sql: "DELETE FROM data_sources WHERE id = ? AND project_id = ?",
    args: [sourceId, projectId],
  });

  return c.json({ success: true, message: "File deleted" });
});

// Query the AI agent
const querySchema = z.object({
  question: z.string().min(1),
  conversation_id: z.string().optional(),
});

projects.post("/:id/query", zValidator("json", querySchema), async (c) => {
  const projectId = c.req.param("id");
  const { question, conversation_id } = c.req.valid("json");
  const db = getDb();

  // Verify project exists
  const projectResult = await db.execute({
    sql: "SELECT * FROM projects WHERE id = ?",
    args: [projectId],
  });

  if (projectResult.rows.length === 0) {
    return c.json({ error: "Project not found" }, 404);
  }

  const project = projectResult.rows[0] as unknown as { status: string };

  // For MVP, allow queries even in discovery_ready status
  if (project.status !== "ready" && project.status !== "discovery_ready") {
    return c.json(
      { error: "Project not ready. Wait for file processing to complete." },
      400
    );
  }

  // Get or create conversation
  let conversationId = conversation_id;
  if (!conversationId) {
    conversationId = nanoid();
    await db.execute({
      sql: `INSERT INTO conversations (id, project_id) VALUES (?, ?)`,
      args: [conversationId, projectId],
    });
  }

  // Store user message
  const userMessageId = nanoid();
  await db.execute({
    sql: `INSERT INTO messages (id, conversation_id, role, content)
          VALUES (?, ?, 'user', ?)`,
    args: [userMessageId, conversationId, question],
  });

  try {
    // Send to Analytics Engine
    const result = await queryAnalytics(projectId, question, conversationId);

    // Store assistant message
    const assistantMessageId = nanoid();
    await db.execute({
      sql: `INSERT INTO messages (id, conversation_id, role, content)
            VALUES (?, ?, 'assistant', ?)`,
      args: [assistantMessageId, conversationId, result.answer],
    });

    return c.json({
      conversation_id: conversationId,
      answer: result.answer,
      sources: result.sources || [],
      // Enhanced response for chat UI
      generated_sql: result.generated_sql,
      result_data: result.result,
      question_type: result.question_type,
      model_used: result.model_used,
    });
  } catch (error) {
    console.error("Query error:", error);
    return c.json({
      answer: "Lo siento, hubo un error al procesar tu pregunta. El agente aun esta en desarrollo.",
      error: String(error)
    });
  }
});

function getFileType(filename: string): string {
  const ext = filename.split(".").pop()?.toLowerCase() || "";
  const typeMap: Record<string, string> = {
    xlsx: "excel",
    xls: "excel",
    csv: "csv",
    pdf: "pdf",
    docx: "word",
    doc: "word",
    png: "image",
    jpg: "image",
    jpeg: "image",
    txt: "text",
    md: "text",
  };
  return typeMap[ext] || "unknown";
}
