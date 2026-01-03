import { Hono } from "hono";
import { zValidator } from "@hono/zod-validator";
import { z } from "zod";
import { getDb } from "../services/database";
import { queryAnalytics } from "../services/analytics";
import { nanoid } from "../lib/utils";

export const query = new Hono();

const querySchema = z.object({
  question: z.string().min(1),
  conversation_id: z.string().optional(),
});

// Send a query to the AI agent
query.post("/:projectId", zValidator("json", querySchema), async (c) => {
  const projectId = c.req.param("projectId");
  const { question, conversation_id } = c.req.valid("json");
  const db = getDb();

  // Verify project exists and is ready
  const projectResult = await db.execute({
    sql: "SELECT * FROM projects WHERE id = ?",
    args: [projectId],
  });

  if (projectResult.rows.length === 0) {
    return c.json({ error: "Project not found" }, 404);
  }

  const project = projectResult.rows[0];
  if (project.status !== "ready") {
    return c.json(
      { error: "Project not ready. Complete onboarding first." },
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

  // Create query record for tracking
  const queryId = nanoid();
  const startTime = Date.now();

  try {
    // Send to Analytics Engine
    const result = await queryAnalytics(projectId, question, conversationId);

    // Calculate latency
    const latencyMs = Date.now() - startTime;

    // Store query record
    await db.execute({
      sql: `INSERT INTO queries (id, project_id, conversation_id, user_question, question_type,
            agent_plan, execution_steps, generated_sql, result, model_used, tokens_input,
            tokens_output, latency_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      args: [
        queryId,
        projectId,
        conversationId,
        question,
        result.question_type || null,
        JSON.stringify(result.agent_plan || null),
        JSON.stringify(result.execution_steps || null),
        result.generated_sql || null,
        JSON.stringify(result.result || null),
        result.model_used || null,
        result.tokens_input || null,
        result.tokens_output || null,
        latencyMs,
      ],
    });

    // Store assistant message
    const assistantMessageId = nanoid();
    await db.execute({
      sql: `INSERT INTO messages (id, conversation_id, role, content, metadata)
            VALUES (?, ?, 'assistant', ?, ?)`,
      args: [
        assistantMessageId,
        conversationId,
        result.answer,
        JSON.stringify({ query_id: queryId }),
      ],
    });

    return c.json({
      conversation_id: conversationId,
      query_id: queryId,
      answer: result.answer,
      sources: result.sources || [],
      latency_ms: latencyMs,
    });
  } catch (error) {
    console.error("Query error:", error);
    return c.json({ error: "Failed to process query" }, 500);
  }
});

// Get conversation history
query.get("/:projectId/conversations/:conversationId", async (c) => {
  const projectId = c.req.param("projectId");
  const conversationId = c.req.param("conversationId");
  const db = getDb();

  const messages = await db.execute({
    sql: `SELECT * FROM messages
          WHERE conversation_id = ?
          ORDER BY created_at ASC`,
    args: [conversationId],
  });

  return c.json({
    conversation_id: conversationId,
    messages: messages.rows,
  });
});

// List all conversations for a project
query.get("/:projectId/conversations", async (c) => {
  const projectId = c.req.param("projectId");
  const db = getDb();

  const conversations = await db.execute({
    sql: `SELECT c.*,
          (SELECT content FROM messages WHERE conversation_id = c.id ORDER BY created_at ASC LIMIT 1) as first_message
          FROM conversations c
          WHERE c.project_id = ?
          ORDER BY c.created_at DESC`,
    args: [projectId],
  });

  return c.json({ conversations: conversations.rows });
});
