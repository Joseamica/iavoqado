import { createClient, type Client } from "@libsql/client";
import { drizzle, type LibSQLDatabase } from "drizzle-orm/libsql";
import * as schema from "./schema";

export * from "./schema";

let client: Client | null = null;
let db: LibSQLDatabase<typeof schema> | null = null;

export function getDb(): LibSQLDatabase<typeof schema> {
  if (!db) {
    const url = process.env.TURSO_DATABASE_URL;
    const authToken = process.env.TURSO_AUTH_TOKEN;

    if (!url) {
      throw new Error("TURSO_DATABASE_URL is not set");
    }

    client = createClient({ url, authToken });
    db = drizzle(client, { schema });
  }

  return db;
}

export function getClient(): Client {
  if (!client) {
    getDb(); // This will initialize both client and db
  }
  return client!;
}

export { schema };
