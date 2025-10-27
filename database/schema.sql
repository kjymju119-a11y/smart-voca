-- database/schema.sql

-- 1. 단어 정보 테이블 (words)
CREATE TABLE IF NOT EXISTS words (
    word_id INTEGER PRIMARY KEY AUTOINCREMENT,
    english TEXT NOT NULL UNIQUE,
    korean TEXT NOT NULL,
    word_class TEXT,                   -- 품사 (명사, 동사 등)
    example_sentence TEXT,
    example_translation TEXT,
    pronunciation TEXT,
    difficulty_level INTEGER NOT NULL DEFAULT 1 CHECK(difficulty_level BETWEEN 1 AND 5), -- 난이도 (1~5)
    memo TEXT,
    is_favorite INTEGER NOT NULL DEFAULT 0 CHECK(is_favorite IN (0, 1)), -- 즐겨찾기 여부
    set_id INTEGER,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    deleted_at TEXT,                   -- 소프트 삭제
    FOREIGN KEY(set_id) REFERENCES word_sets(set_id)
);
CREATE INDEX IF NOT EXISTS idx_words_english ON words(english);

-- 2. 단어 세트 테이블 (word_sets)
CREATE TABLE IF NOT EXISTS word_sets (
    set_id INTEGER PRIMARY KEY AUTOINCREMENT,
    set_name TEXT NOT NULL UNIQUE,
    description TEXT,
    total_words INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
CREATE INDEX IF NOT EXISTS idx_word_sets_name ON word_sets(set_name);

-- 3. 학습 이력 테이블 (learning_records)
CREATE TABLE IF NOT EXISTS learning_records (
    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
    word_id INTEGER NOT NULL,
    learning_type TEXT NOT NULL,       -- 'flashcard', 'quiz', 'test'
    is_correct INTEGER NOT NULL CHECK(is_correct IN (0, 1)), -- 정답 여부
    difficulty_adjustment INTEGER,     -- 난이도 조정값 (SRS 알고리즘에 사용)
    recorded_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY(word_id) REFERENCES words(word_id)
);
CREATE INDEX IF NOT EXISTS idx_learning_records_word_id ON learning_records(word_id);

-- 4. 단어 통계 테이블 (word_statistics)
CREATE TABLE IF NOT EXISTS word_statistics (
    stat_id INTEGER PRIMARY KEY AUTOINCREMENT,
    word_id INTEGER NOT NULL UNIQUE,
    total_learning_count INTEGER NOT NULL DEFAULT 0,
    correct_count INTEGER NOT NULL DEFAULT 0,
    incorrect_count INTEGER NOT NULL DEFAULT 0,
    accuracy_rate REAL NOT NULL DEFAULT 0.0,
    mastery_level INTEGER NOT NULL DEFAULT 0 CHECK(mastery_level BETWEEN 0 AND 5), -- 숙련도
    next_review_date TEXT,             -- 다음 복습일 (SRS)
    updated_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY(word_id) REFERENCES words(word_id)
);
CREATE INDEX IF NOT EXISTS idx_word_statistics_word_id ON word_statistics(word_id);

-- 5. 사용자 설정 테이블 (user_settings)
CREATE TABLE IF NOT EXISTS user_settings (
    setting_key TEXT PRIMARY KEY,
    setting_value TEXT,
    description TEXT
);

-- 초기 설정값 삽입 (만약 테이블이 비어있다면)
INSERT OR IGNORE INTO user_settings (setting_key, setting_value, description) VALUES
('daily_target_words', '20', '일일 목표 단어 수'),
('theme_mode', 'light', '테마 모드 (light/dark)'),
('auto_play_sound', '1', 'TTS 자동 재생 여부 (0/1)');