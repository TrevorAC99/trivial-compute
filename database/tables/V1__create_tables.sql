-- Categories
CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    color VARCHAR(7) NOT NULL -- hex code or color name
);

-- Questions
CREATE TABLE IF NOT EXISTS questions (
    id SERIAL PRIMARY KEY,
    question_text TEXT NOT NULL,
    category_id INTEGER REFERENCES categories(id) ON DELETE CASCADE,
    media_url TEXT,  -- optional direct media link
    answer TEXT NOT NULL,
    type VARCHAR(20) CHECK (type IN ('multiple_choice', 'free_response')) NOT NULL,
    options TEXT[] NULL,
    difficulty VARCHAR(20) CHECK (difficulty IN ('easy', 'medium', 'hard')) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE
);

-- Multiple Choice Options
CREATE TABLE IF NOT EXISTS choices (
    id SERIAL PRIMARY KEY,
    question_id INTEGER REFERENCES questions(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    is_correct BOOLEAN DEFAULT FALSE
);

-- Media Attachments (optional)
CREATE TABLE IF NOT EXISTS question_media (
    id SERIAL PRIMARY KEY,
    question_id INTEGER REFERENCES questions(id) ON DELETE CASCADE,
    media_type VARCHAR(10) CHECK (media_type IN ('image', 'audio', 'video')),
    url TEXT NOT NULL,
    mime_type VARCHAR(50)
);
