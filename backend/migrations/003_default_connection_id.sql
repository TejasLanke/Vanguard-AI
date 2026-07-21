-- Makes the selected SIEM connection unambiguous when several use the same type.
ALTER TABLE user_settings
ADD COLUMN IF NOT EXISTS default_connection_id uuid REFERENCES saved_connections(id) ON DELETE SET NULL;
