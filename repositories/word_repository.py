# repositories/word_repository.py (업데이트)

# ... (기존 임포트 유지) ...
from database.db_manager import transaction
from utils.exceptions import DatabaseError
from config.logger_config import app_logger
from utils.date_helper import get_current_timestamp

class WordRepository:
    """단어(words) 및 단어 통계(word_statistics) 테이블 관리"""

    def get_all_words(self):
        # ... (기존 코드 유지) ...
        sql = """
        SELECT w.*, s.set_name 
        FROM words w
        LEFT JOIN word_sets s ON w.set_id = s.set_id
        WHERE w.deleted_at IS NULL
        ORDER BY w.english ASC
        """
        try:
            with transaction() as conn:
                cursor = conn.execute(sql)
                # sqlite3.Row 객체를 딕셔너리로 변환하여 반환
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            app_logger.error(f"단어 목록 조회 실패: {e}", exc_info=True)
            raise DatabaseError("단어 목록을 불러오는 데 실패했습니다.")

    def get_word_by_english(self, english: str):
        # ... (기존 코드 유지) ...
        sql = "SELECT * FROM words WHERE english = ? AND deleted_at IS NULL"
        try:
            with transaction() as conn:
                cursor = conn.execute(sql, (english.strip(),))
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            app_logger.error(f"단어 조회 실패 (English: {english}): {e}")
            raise DatabaseError("단어 조회에 실패했습니다.")

    def get_word_by_id(self, word_id: int) -> dict:
        """ID로 단어와 통계 정보를 함께 조회합니다."""
        sql = """
        SELECT 
            w.*, ws.total_learning_count, ws.correct_count, ws.incorrect_count, 
            ws.accuracy_rate, ws.mastery_level, ws.next_review_date
        FROM words w
        LEFT JOIN word_statistics ws ON w.word_id = ws.word_id
        WHERE w.word_id = ? AND w.deleted_at IS NULL
        """
        try:
            with transaction() as conn:
                cursor = conn.execute(sql, (word_id,))
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            app_logger.error(f"단어 ID 조회 실패 (ID: {word_id}): {e}")
            raise DatabaseError("단어 조회에 실패했습니다.")
            
    def add_word(self, data: dict) -> int:
        """새 단어를 추가하고, word_statistics 테이블에 초기 통계를 기록합니다."""
        current_time = get_current_timestamp()
        
        # ... (기존 sql_word 및 params 정의 코드 유지) ...
        sql_word = """
        INSERT INTO words 
        (english, korean, word_class, example_sentence, example_translation, 
         pronunciation, difficulty_level, memo, is_favorite, set_id, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        # set_id가 없을 경우 None 처리
        params = (
            data.get('english', '').strip(),
            data.get('korean', '').strip(),
            data.get('word_class'),
            data.get('example_sentence'),
            data.get('example_translation'),
            data.get('pronunciation'),
            data.get('difficulty_level', 1),
            data.get('memo'),
            data.get('is_favorite', 0),
            data.get('set_id'),
            current_time,
            current_time,
        )

        try:
            with transaction() as conn:
                cursor = conn.execute(sql_word, params)
                word_id = cursor.lastrowid
                
                # word_statistics 테이블 초기화 (날짜는 오늘로)
                sql_stat = """
                INSERT INTO word_statistics 
                (word_id, total_learning_count, correct_count, incorrect_count, accuracy_rate, 
                 mastery_level, updated_at, next_review_date)
                VALUES (?, 0, 0, 0, 0.0, 0, ?, date('now', 'localtime'))
                """
                conn.execute(sql_stat, (word_id, current_time))
                
                app_logger.info(f"단어 추가 완료 (ID: {word_id}, Word: {data['english']})")
                return word_id
        except Exception as e:
            app_logger.error(f"단어 추가 실패: {e}", exc_info=True)
            raise DatabaseError("새 단어를 데이터베이스에 추가하는 데 실패했습니다.")

    def update_word(self, word_id: int, data: dict):
        # ... (기존 코드 유지) ...
        current_time = get_current_timestamp()
        
        updates = []
        params = []
        
        fields = [
            # ('english', data.get('english', '').strip()), # 영어 단어는 수정하지 않도록 처리
            ('korean', data.get('korean', '').strip()),
            ('word_class', data.get('word_class')),
            ('example_sentence', data.get('example_sentence')),
            ('example_translation', data.get('example_translation')),
            ('pronunciation', data.get('pronunciation')),
            ('difficulty_level', data.get('difficulty_level')),
            ('memo', data.get('memo')),
            ('is_favorite', data.get('is_favorite')),
            ('set_id', data.get('set_id')),
        ]
        
        for field_name, value in fields:
            # None이 아닌 값만 업데이트 대상에 추가
            if value is not None:
                updates.append(f"{field_name} = ?")
                params.append(value)
            # set_id는 None 값도 업데이트될 수 있도록 명시적 체크 (set_id=NULL 허용)
            elif field_name == 'set_id' and 'set_id' in data:
                 updates.append(f"{field_name} = ?")
                 params.append(None)


        if not updates:
            app_logger.warning(f"Word ID {word_id}: 업데이트할 데이터가 없습니다.")
            return

        updates.append("updated_at = ?")
        params.append(current_time)
        params.append(word_id)
        
        sql = f"UPDATE words SET {', '.join(updates)} WHERE word_id = ?"

        try:
            with transaction() as conn:
                conn.execute(sql, tuple(params))
                app_logger.info(f"단어 업데이트 완료 (ID: {word_id})")
        except Exception as e:
            app_logger.error(f"단어 업데이트 실패 (ID: {word_id}): {e}", exc_info=True)
            raise DatabaseError("단어 정보를 수정하는 데 실패했습니다.")

    def delete_word_softly(self, word_id: int):
        # ... (기존 코드 유지) ...
        current_time = get_current_timestamp()
        sql = "UPDATE words SET deleted_at = ?, updated_at = ? WHERE word_id = ?"
        
        try:
            with transaction() as conn:
                conn.execute(sql, (current_time, current_time, word_id))
                app_logger.info(f"단어 소프트 삭제 완료 (ID: {word_id})")
        except Exception as e:
            app_logger.error(f"단어 소프트 삭제 실패 (ID: {word_id}): {e}", exc_info=True)
            raise DatabaseError("단어 삭제 처리에 실패했습니다.")

    def get_word_set_id(self, word_id: int) -> int or None:
        # ... (기존 코드 유지) ...
        sql = "SELECT set_id FROM words WHERE word_id = ? AND deleted_at IS NULL"
        try:
            with transaction() as conn:
                cursor = conn.execute(sql, (word_id,))
                result = cursor.fetchone()
                return result['set_id'] if result else None
        except Exception as e:
            app_logger.error(f"단어 세트 ID 조회 실패 (ID: {word_id}): {e}")
            return None