import { Hono } from "hono";
import { getDb } from "../services/database";
import { uploadToR2 } from "../services/storage";
import { sendToAnalytics } from "../services/analytics";
import { nanoid } from "../lib/utils";

export const upload = new Hono();

// Upload files to a project
upload.post("/:projectId", async (c) => {
  const projectId = c.req.param("projectId");
  const db = getDb();

  // Verify project exists
  const projectResult = await db.execute({
    sql: "SELECT * FROM projects WHERE id = ?",
    args: [projectId],
  });

  if (projectResult.rows.length === 0) {
    return c.json({ error: "Project not found" }, 404);
  }

  // Parse multipart form data
  const formData = await c.req.formData();
  const files = formData.getAll("files") as File[];

  if (files.length === 0) {
    return c.json({ error: "No files provided" }, 400);
  }

  const uploadedFiles = [];

  for (const file of files) {
    const id = nanoid();
    const fileType = getFileType(file.name);
    const storagePath = `projects/${projectId}/sources/${id}/${file.name}`;

    // Upload to R2
    await uploadToR2(storagePath, file);

    // Create data_source record
    await db.execute({
      sql: `INSERT INTO data_sources (id, project_id, original_filename, file_type, storage_path, status)
            VALUES (?, ?, ?, ?, ?, 'pending')`,
      args: [id, projectId, file.name, fileType, storagePath],
    });

    uploadedFiles.push({
      id,
      filename: file.name,
      type: fileType,
      status: "pending",
    });
  }

  // Trigger analytics processing (async)
  sendToAnalytics(projectId, uploadedFiles.map((f) => f.id)).catch(console.error);

  return c.json({
    message: `${files.length} file(s) uploaded`,
    files: uploadedFiles,
  });
});

// Get upload status for a project
upload.get("/:projectId/status", async (c) => {
  const projectId = c.req.param("projectId");
  const db = getDb();

  const result = await db.execute({
    sql: `SELECT id, original_filename, file_type, status, tables_extracted, entities_extracted, created_at
          FROM data_sources WHERE project_id = ? ORDER BY created_at DESC`,
    args: [projectId],
  });

  return c.json({ files: result.rows });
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
