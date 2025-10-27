# repositories/word_set_repository.py (업데이트)

import sqlite3 # 임포트 확인
# ... (기존 임포트 유지) ...
from database.db_manager import transaction
from utils.exceptions import DatabaseError
from config.logger_config import app_logger
from utils.date_helper import get_current_timestamp

class WordSetRepository:
    """단어 세트(word_sets) 테이블 관리"""

    def get_all_sets(self):
        # ... (기존 코드 유지) ...
        sql = "SELECT * FROM word_sets ORDER BY set_name ASC"
        try:
            with transaction() as conn:
                cursor = conn.execute(sql)
                # '전체 단어'를 위한 기본 옵션 추가 (DB 쿼리에 포함되지 않는 가상 세트)
                all_set = {'set_id': None, 'set_name': '전체 단어', 'total_words': self._get_total_word_count(conn)}
                sets = [dict(row) for row in cursor.fetchall()]
                return [all_set] + sets
        except Exception as e:
            app_logger.error(f"단어 세트 목록 조회 실패: {e}", exc_info=True)
            raise DatabaseError("단어 세트 목록을 불러오는 데 실패했습니다.")

    def _get_total_word_count(self, conn):
        # ... (기존 코드 유지) ...
        sql = "SELECT COUNT(*) FROM words WHERE deleted_at IS NULL"
        cursor = conn.execute(sql)
        return cursor.fetchone()[0]

    def add_set(self, set_name: str, description: str = None) -> int:
        # ... (기존 코드 유지) ...
        current_time = get_current_timestamp()
        sql = """
        INSERT INTO word_sets (set_name, description, created_at, updated_at)
        VALUES (?, ?, ?, ?)
        """
        try:
            with transaction() as conn:
                cursor = conn.execute(sql, (set_name.strip(), description, current_time, current_time))
                set_id = cursor.lastrowid
                app_logger.info(f"단어 세트 추가 완료 (ID: {set_id}, Name: {set_name})")
                return set_id
        except sqlite3.IntegrityError:
            # UNIQUE 제약 조건 위반 (세트 이름 중복)
            app_logger.warning(f"세트 이름 중복 시도: {set_name}")
            raise DatabaseError(f"세트 이름 '{set_name}'이(가) 이미 존재합니다.")
        except Exception as e:
            app_logger.error(f"단어 세트 추가 실패 (Name: {set_name}): {e}", exc_info=True)
            raise DatabaseError("단어 세트를 추가하는 데 실패했습니다.")

    def get_set_by_name(self, set_name: str):
        """세트 이름으로 세트를 조회합니다."""
        sql = "SELECT * FROM word_sets WHERE set_name = ?"
        try:
            with transaction() as conn:
                cursor = conn.execute(sql, (set_name.strip(),))
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            app_logger.error(f"세트 조회 실패 (Name: {set_name}): {e}")
            raise DatabaseError("세트 조회에 실패했습니다.")
    
    def update_set_name(self, set_id: int, new_name: str):
        """단어 세트의 이름을 수정합니다."""
        current_time = get_current_timestamp()
        sql = "UPDATE word_sets SET set_name = ?, updated_at = ? WHERE set_id = ?"
        try:
            with transaction() as conn:
                conn.execute(sql, (new_name.strip(), current_time, set_id))
                app_logger.info(f"단어 세트 이름 수정 완료 (ID: {set_id}, New Name: {new_name})")
        except sqlite3.IntegrityError:
            raise DatabaseError(f"세트 이름 '{new_name}'이(가) 이미 존재합니다. 다른 이름을 사용하세요.")
        except Exception as e:
            app_logger.error(f"세트 이름 수정 실패 (ID: {set_id}): {e}", exc_info=True)
            raise DatabaseError("단어 세트 이름 수정에 실패했습니다.")

    def delete_set(self, set_id: int):
        """단어 세트를 삭제하고, 소속 단어의 set_id를 NULL로 업데이트합니다."""
        # 1. 단어들의 set_id를 NULL로 업데이트 (Soft delete for words)
        sql_update_words = "UPDATE words SET set_id = NULL, updated_at = ? WHERE set_id = ?"
        # 2. 세트 자체 삭제 (Hard delete for set)
        sql_delete_set = "DELETE FROM word_sets WHERE set_id = ?"
        
        current_time = get_current_timestamp()

        try:
            with transaction() as conn:
                conn.execute(sql_update_words, (current_time, set_id))
                conn.execute(sql_delete_set, (set_id,))
                app_logger.info(f"단어 세트 삭제 및 소속 단어 업데이트 완료 (ID: {set_id})")
        except Exception as e:
            app_logger.error(f"단어 세트 삭제 실패 (ID: {set_id}): {e}", exc_info=True)
            raise DatabaseError("단어 세트 삭제 처리에 실패했습니다.")

    def update_total_words_count(self, set_id: int):
        # ... (기존 코드 유지) ...
        if set_id is None:
            return 

        sql = """
        UPDATE word_sets
        SET total_words = (
            SELECT COUNT(word_id) FROM words 
            WHERE set_id = ? AND deleted_at IS NULL
        ), updated_at = ?
        WHERE set_id = ?
        """
        try:
            with transaction() as conn:
                conn.execute(sql, (set_id, get_current_timestamp(), set_id))
                app_logger.debug(f"세트 단어 수 갱신 완료 (ID: {set_id})")
        except Exception as e:
            app_logger.error(f"세트 단어 수 갱신 실패 (ID: {set_id}): {e}")
            pass