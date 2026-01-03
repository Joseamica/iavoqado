import { Hono } from "hono";
import { cors } from "hono/cors";
import { logger } from "hono/logger";
import { health } from "./routes/health";
import { projects } from "./routes/projects";
import { upload } from "./routes/upload";
import { onboarding } from "./routes/onboarding";
import { query } from "./routes/query";
import { initDb } from "./services/database";

// Initialize database on startup
initDb().then(() => {
  console.log("Database migrations completed");
}).catch((err) => {
  console.error("Database initialization failed:", err);
});

const app = new Hono();

// Middleware
app.use("*", logger());
app.use(
  "*",
  cors({
    origin: ["http://localhost:3000"],
    credentials: true,
  })
);

// Routes
app.route("/api/health", health);
app.route("/api/projects", projects);
app.route("/api/upload", upload);
app.route("/api/onboarding", onboarding);
app.route("/api/query", query);

// Root
app.get("/", (c) => {
  return c.json({
    name: "IAvoqado API Gateway",
    version: "0.1.0",
    status: "running",
  });
});

const port = process.env.PORT || 3001;

console.log(`IAvoqado API Gateway running on http://localhost:${port}`);

export default {
  port,
  fetch: app.fetch,
};
