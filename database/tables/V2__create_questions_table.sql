

-- Table Questions
CREATE TABLE IF NOT EXISTS questions (
    id SERIAL PRIMARY KEY,
    question_text TEXT NOT NULL,
    category_id INTEGER REFERENCES categories(id) ON DELETE CASCADE,
    media_url TEXT,  -- optional: convenience access to primary media
    answer TEXT NOT NULL,
    type VARCHAR(20) CHECK (type IN ('multiple_choice', 'free_response')) NOT NULL,
    difficulty VARCHAR(20) CHECK (difficulty IN ('easy', 'medium', 'hard')) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE
);
