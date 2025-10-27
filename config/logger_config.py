# config/logger_config.py

import logging
import logging.handlers
import os
from config.constants import LOG_DIR, LOG_FILE, LOG_MAX_BYTES, LOG_BACKUP_COUNT, LOG_LEVEL

def setup_logging():
    """애플리케이션의 로깅 시스템을 설정합니다."""
    
    # 로그 디렉토리 생성
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)
        
    log_file_path = os.path.join(LOG_DIR, LOG_FILE)
    
    # 로거 인스턴스 생성
    logger = logging.getLogger('VocabularyAppLogger')
    logger.setLevel(LOG_LEVEL)

    # 포맷터 정의
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )

    # 1. 파일 핸들러 (RotatingFileHandler)
    # 로그 파일 크기가 초과되면 자동 로테이션
    file_handler = logging.handlers.RotatingFileHandler(
        log_file_path,
        maxBytes=LOG_MAX_BYTES,
        backupCount=LOG_BACKUP_COUNT,
        encoding='utf-8'
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # 2. 콘솔 핸들러 (StreamHandler)
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    logger.info("로깅 시스템 초기화 완료")
    return logger

app_logger = setup_logging()