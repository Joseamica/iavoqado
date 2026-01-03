import { Hono } from "hono";
import { zValidator } from "@hono/zod-validator";
import { z } from "zod";
import { getDb } from "../services/database";

export const onboarding = new Hono();

// Get pending onboarding questions for a project
onboarding.get("/:projectId/questions", async (c) => {
  const projectId = c.req.param("projectId");
  const db = getDb();

  const result = await db.execute({
    sql: `SELECT * FROM onboarding_questions
          WHERE project_id = ? AND answer IS NULL
          ORDER BY created_at ASC`,
    args: [projectId],
  });

  return c.json({ questions: result.rows });
});

// Get all onboarding questions (including answered)
onboarding.get("/:projectId/questions/all", async (c) => {
  const projectId = c.req.param("projectId");
  const db = getDb();

  const result = await db.execute({
    sql: `SELECT * FROM onboarding_questions
          WHERE project_id = ?
          ORDER BY created_at ASC`,
    args: [projectId],
  });

  return c.json({ questions: result.rows });
});

const answerSchema = z.object({
  answer: z.string(),
});

// Answer an onboarding question
onboarding.post(
  "/:projectId/questions/:questionId/answer",
  zValidator("json", answerSchema),
  async (c) => {
    const projectId = c.req.param("projectId");
    const questionId = c.req.param("questionId");
    const { answer } = c.req.valid("json");
    const db = getDb();

    // Update the question with the answer
    await db.execute({
      sql: `UPDATE onboarding_questions
            SET answer = ?, answered_at = unixepoch()
            WHERE id = ? AND project_id = ?`,
      args: [answer, questionId, projectId],
    });

    // Check if all questions are answered
    const pendingResult = await db.execute({
      sql: `SELECT COUNT(*) as count FROM onboarding_questions
            WHERE project_id = ? AND answer IS NULL`,
      args: [projectId],
    });

    const pendingCount = pendingResult.rows[0]?.count as number;

    // If all questions answered, update project status
    if (pendingCount === 0) {
      await db.execute({
        sql: `UPDATE projects SET status = 'ready' WHERE id = ?`,
        args: [projectId],
      });
    }

    return c.json({
      success: true,
      remaining_questions: pendingCount,
      project_ready: pendingCount === 0,
    });
  }
);

// Skip an onboarding question
onboarding.post("/:projectId/questions/:questionId/skip", async (c) => {
  const projectId = c.req.param("projectId");
  const questionId = c.req.param("questionId");
  const db = getDb();

  await db.execute({
    sql: `UPDATE onboarding_questions
          SET answer = '[SKIPPED]', answered_at = unixepoch()
          WHERE id = ? AND project_id = ?`,
    args: [questionId, projectId],
  });

  return c.json({ success: true });
});
