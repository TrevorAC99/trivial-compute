-- Table for Categories
CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    color VARCHAR(7) NOT NULL -- hex code or color name
);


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


-- Table for Choices (for multiple choice only)
CREATE TABLE IF NOT EXISTS choices (
    id SERIAL PRIMARY KEY,
    question_id INTEGER REFERENCES questions(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    is_correct BOOLEAN DEFAULT FALSE
);

-- Table for Media attachments (for questions)
CREATE TABLE IF NOT EXISTS question_media (
    id SERIAL PRIMARY KEY,
    question_id INTEGER REFERENCES questions(id) ON DELETE CASCADE,
    media_type VARCHAR(10) CHECK (media_type IN ('image', 'audio', 'video')),
    url TEXT NOT NULL,
    mime_type VARCHAR(50)
);

CREATE TABLE games (
    id SERIAL PRIMARY KEY,
    category_ids INT[] NOT NULL, -- 4 category IDs assigned at game start
    current_turn INT NOT NULL DEFAULT 0,
    is_finished BOOLEAN DEFAULT FALSE
);

CREATE TABLE players (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    game_id INT REFERENCES games(id) ON DELETE CASCADE,
    position_x INT NOT NULL DEFAULT 4, -- Starting center (4,4)
    position_y INT NOT NULL DEFAULT 4
);

CREATE TABLE player_chips (
    player_id INT REFERENCES players(id) ON DELETE CASCADE,
    category_id INT REFERENCES categories(id),
    PRIMARY KEY (player_id, category_id)
);

CREATE TABLE moves (
    id SERIAL PRIMARY KEY,
    game_id INT REFERENCES games(id) ON DELETE CASCADE,
    player_id INT REFERENCES players(id) ON DELETE CASCADE,
    from_x INT,
    from_y INT,
    to_x INT,
    to_y INT,
    die_roll INT,
    category_id INT,
    is_correct BOOLEAN,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
