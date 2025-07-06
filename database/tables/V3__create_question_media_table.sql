-- Table for Media attachments (for questions)
CREATE TABLE IF NOT EXISTS question_media (
    id SERIAL PRIMARY KEY,
    question_id INTEGER REFERENCES questions(id) ON DELETE CASCADE,
    media_type VARCHAR(10) CHECK (media_type IN ('image', 'audio', 'video')),
    url TEXT NOT NULL,
    mime_type VARCHAR(50)
);
