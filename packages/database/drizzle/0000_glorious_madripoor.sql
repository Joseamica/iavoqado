CREATE TABLE `context_chunks` (
	`id` text PRIMARY KEY NOT NULL,
	`project_id` text NOT NULL,
	`data_source_id` text NOT NULL,
	`content` text NOT NULL,
	`chunk_index` integer NOT NULL,
	`source_type` text,
	`embedding` blob,
	`created_at` integer DEFAULT (unixepoch())
);
--> statement-breakpoint
CREATE TABLE `conversations` (
	`id` text PRIMARY KEY NOT NULL,
	`project_id` text NOT NULL,
	`created_at` integer DEFAULT (unixepoch())
);
--> statement-breakpoint
CREATE TABLE `data_sources` (
	`id` text PRIMARY KEY NOT NULL,
	`project_id` text NOT NULL,
	`original_filename` text NOT NULL,
	`file_type` text NOT NULL,
	`storage_path` text,
	`parquet_path` text,
	`has_data_tables` integer DEFAULT false,
	`has_context` integer DEFAULT false,
	`tables_extracted` text,
	`entities_extracted` text,
	`status` text DEFAULT 'pending',
	`text_content` text,
	`metadata` text,
	`file_hash` text,
	`file_size` integer,
	`structure_hash` text,
	`date_range_start` text,
	`date_range_end` text,
	`action_taken` text,
	`target_table` text,
	`needs_confirmation` integer DEFAULT false,
	`confirmation_options` text,
	`created_at` integer DEFAULT (unixepoch()),
	FOREIGN KEY (`project_id`) REFERENCES `projects`(`id`) ON UPDATE no action ON DELETE no action
);
--> statement-breakpoint
CREATE TABLE `messages` (
	`id` text PRIMARY KEY NOT NULL,
	`conversation_id` text NOT NULL,
	`role` text NOT NULL,
	`content` text NOT NULL,
	`metadata` text,
	`created_at` integer DEFAULT (unixepoch()),
	FOREIGN KEY (`conversation_id`) REFERENCES `conversations`(`id`) ON UPDATE no action ON DELETE no action
);
--> statement-breakpoint
CREATE TABLE `onboarding_questions` (
	`id` text PRIMARY KEY NOT NULL,
	`project_id` text NOT NULL,
	`question` text NOT NULL,
	`question_type` text NOT NULL,
	`context` text,
	`answer` text,
	`answered_at` integer,
	`created_at` integer DEFAULT (unixepoch())
);
--> statement-breakpoint
CREATE TABLE `projects` (
	`id` text PRIMARY KEY NOT NULL,
	`name` text NOT NULL,
	`vertical` text DEFAULT 'restaurant',
	`vertical_confidence` real,
	`status` text DEFAULT 'onboarding',
	`schema_registry` text,
	`business_context` text,
	`parquet_base_url` text,
	`created_at` integer DEFAULT (unixepoch())
);
--> statement-breakpoint
CREATE TABLE `queries` (
	`id` text PRIMARY KEY NOT NULL,
	`project_id` text NOT NULL,
	`conversation_id` text,
	`user_question` text NOT NULL,
	`question_type` text,
	`agent_plan` text,
	`execution_steps` text,
	`generated_sql` text,
	`result` text,
	`model_used` text,
	`tokens_input` integer,
	`tokens_output` integer,
	`latency_ms` integer,
	`created_at` integer DEFAULT (unixepoch())
);
