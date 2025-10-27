# config/constants.py

# --- 애플리케이션 정보 ---
APP_NAME = "Vocabulary Manager"
APP_VERSION = "1.0.0"

# --- 경로 설정 ---
DB_NAME = "vocabulary.db"
LOG_DIR = "logs"
DB_DIR = "database"

# --- UI 설정 ---
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800

# --- DB 설정 ---
DB_PRAGMAS = {
    'journal_mode': 'WAL',
    'foreign_keys': 'ON'
}

# --- 로깅 설정 ---
LOG_FILE = "app.log"
LOG_LEVEL = "INFO"
LOG_MAX_BYTES = 1024 * 1024 * 5  # 5 MB
LOG_BACKUP_COUNT = 3