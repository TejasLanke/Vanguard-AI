-- Adds account-level display and encrypted Gemini configuration fields.
-- Run this once against an existing database after 001_initial.sql.
ALTER TABLE user_settings ADD COLUMN IF NOT EXISTS display_name varchar(120);
ALTER TABLE user_settings ADD COLUMN IF NOT EXISTS gemini_api_key_ciphertext varchar(1024);
