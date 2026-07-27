-- Moves Gemini output control from process configuration to account-level intelligence settings.
ALTER TABLE user_settings
ADD COLUMN IF NOT EXISTS max_output_tokens integer NOT NULL DEFAULT 2048;
