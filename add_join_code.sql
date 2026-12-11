ALTER TABLE subjects ADD COLUMN IF NOT EXISTS join_code TEXT;
CREATE UNIQUE INDEX IF NOT EXISTS subjects_join_code_key ON subjects (join_code);
NOTIFY pgrst, 'reload schema';
