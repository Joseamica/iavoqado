import { Hono } from "hono";
import { getDb } from "../services/database";

export const health = new Hono();

health.get("/", async (c) => {
  const checks = {
    api: "ok",
    database: "unknown",
    analytics_engine: "unknown",
    timestamp: new Date().toISOString(),
  };

  // Check Turso connection
  try {
    const db = getDb();
    await db.execute("SELECT 1");
    checks.database = "ok";
  } catch (error) {
    checks.database = "error";
  }

  // Check Analytics Engine
  try {
    const analyticsUrl = process.env.ANALYTICS_ENGINE_URL || "http://localhost:8000";
    const response = await fetch(`${analyticsUrl}/health`);
    checks.analytics_engine = response.ok ? "ok" : "error";
  } catch (error) {
    checks.analytics_engine = "unreachable";
  }

  const allOk = Object.values(checks).every(
    (v) => v === "ok" || v === checks.timestamp
  );

  return c.json(checks, allOk ? 200 : 503);
});
