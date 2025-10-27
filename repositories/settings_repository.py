# repositories/settings_repository.py

from database.db_manager import transaction, get_db_path
from utils.exceptions import DatabaseError, ValidationError
from config.logger_config import app_logger
from utils.date_helper import get_current_timestamp
import shutil
import os

class SettingsRepository:
    """사용자 설정(user_settings) 및 데이터베이스 관리 (백업/복원)"""

    def __init__(self):
        # Setting 테이블이 존재하지 않을 경우를 대비하여 DB Manager에서 초기화
        pass

    def get_setting(self, setting_key: str) -> str:
        """단일 설정 값을 조회합니다."""
        sql = "SELECT setting_value FROM user_settings WHERE setting_key = ?"
        try:
            with transaction() as conn:
                cursor = conn.execute(sql, (setting_key,))
                row = cursor.fetchone()
                return row['setting_value'] if row else None
        except Exception as e:
            app_logger.error(f"설정 조회 실패 (Key: {setting_key}): {e}")
            return None

    def update_setting(self, setting_key: str, setting_value: str):
        """설정 값을 업데이트하거나 존재하지 않으면 삽입합니다."""
        current_time = get_current_timestamp()
        
        # UPSERT 로직 (SQLite에서 REPLACE INTO 또는 INSERT OR REPLACE 사용)
        sql = """
        INSERT OR REPLACE INTO user_settings 
        (setting_key, setting_value, updated_at)
        VALUES (?, ?, ?)
        """
        try:
            with transaction() as conn:
                conn.execute(sql, (setting_key, setting_value, current_time))
            app_logger.info(f"설정 업데이트 완료 (Key: {setting_key}, Value: {setting_value})")
        except Exception as e:
            app_logger.error(f"설정 업데이트 실패 (Key: {setting_key}): {e}")
            raise DatabaseError("설정 정보를 저장하는 데 실패했습니다.")

    def get_all_settings(self) -> dict:
        """모든 설정 값을 딕셔너리로 조회합니다."""
        sql = "SELECT setting_key, setting_value FROM user_settings"
        try:
            with transaction() as conn:
                cursor = conn.execute(sql)
                return {row['setting_key']: row['setting_value'] for row in cursor.fetchall()}
        except Exception as e:
            app_logger.error(f"모든 설정 조회 실패: {e}")
            return {}

    def backup_database(self, destination_path: str) -> str:
        """현재 SQLite DB 파일을 지정된 경로로 복사합니다."""
        db_path = get_db_path()
        backup_filename = f"vocabulary_backup_{get_current_timestamp(format_str='%Y%m%d_%H%M%S')}.db"
        full_backup_path = os.path.join(destination_path, backup_filename)
        
        try:
            shutil.copyfile(db_path, full_backup_path)
            app_logger.info(f"DB 백업 성공: {full_backup_path}")
            return full_backup_path
        except Exception as e:
            app_logger.error(f"DB 백업 실패: {e}")
            raise DatabaseError("데이터베이스 파일을 백업하는 데 실패했습니다.")

    def restore_database(self, source_path: str):
        """지정된 파일로 현재 SQLite DB 파일을 덮어씁니다."""
        if not os.path.exists(source_path):
            raise FileNotFoundError(f"복원할 파일이 존재하지 않습니다: {source_path}")
            
        db_path = get_db_path()
        
        try:
            # 안전을 위해 현재 DB를 임시 백업
            temp_backup_path = db_path + ".temp_bak"
            shutil.copyfile(db_path, temp_backup_path) 
            
            # 복원 실행
            shutil.copyfile(source_path, db_path)
            
            # 임시 백업 파일 제거
            os.remove(temp_backup_path) 
            
            app_logger.warning("DB 복원 성공: 애플리케이션을 재시작해야 변경사항이 적용됩니다.")
        except Exception as e:
            app_logger.error(f"DB 복원 실패: {e}")
            # 복원 실패 시 임시 백업에서 복구 시도 (선택적)
            try:
                if os.path.exists(temp_backup_path):
                    shutil.copyfile(temp_backup_path, db_path)
                    os.remove(temp_backup_path)
                    app_logger.warning("복원 실패로 인해 DB를 임시 백업에서 롤백했습니다.")
            except Exception as rollback_e:
                 app_logger.critical(f"DB 복원 실패 및 롤백 실패: {rollback_e}")
                 
            raise DatabaseError("데이터베이스 파일을 복원하는 데 실패했습니다.")
            
    def reset_database(self):
        """모든 단어, 학습 기록, 통계, 세트 데이터를 초기화합니다."""
        sqls = [
            "DELETE FROM words",
            "DELETE FROM word_sets",
            "DELETE FROM learning_records",
            "DELETE FROM word_statistics",
            # user_settings는 유지 (설정값은 그대로)
        ]
        
        try:
            with transaction() as conn:
                for sql in sqls:
                    conn.execute(sql)
                
                # word_sets 테이블의 '전체 단어' 세트 복구 (만약 구현했다면)
                # 구현하지 않았다면, main.py 실행 시 db_manager가 초기화해줌
                
            app_logger.warning("DB (단어 및 학습 데이터) 초기화 완료")
            return True
        except Exception as e:
            app_logger.error(f"DB 초기화 실패: {e}")
            raise DatabaseError("단어 및 학습 데이터를 초기화하는 데 실패했습니다.")