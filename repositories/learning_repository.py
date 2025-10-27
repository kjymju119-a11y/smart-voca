# repositories/learning_repository.py

from database.db_manager import transaction
from utils.exceptions import DatabaseError
from config.logger_config import app_logger
from utils.date_helper import get_current_timestamp
from math import log

class LearningRepository:
    """학습 이력 (learning_records) 및 단어 통계 (word_statistics) 테이블 관리"""

    def record_learning(self, word_id: int, is_correct: bool, learning_mode: str):
        """
        학습 이력을 기록하고 단어 통계(word_statistics)를 업데이트합니다.
        
        Args:
            word_id: 학습한 단어의 ID
            is_correct: 정답 여부 (True/False)
            learning_mode: 학습 모드 ('quiz', 'flashcard', 'test' 등)
        """
        current_time = get_current_timestamp()
        
        # 1. learning_records에 이력 추가
        sql_record = """
        INSERT INTO learning_records 
        (word_id, is_correct, learning_date, learning_mode)
        VALUES (?, ?, ?, ?)
        """
        
        # 2. word_statistics 업데이트 및 다음 복습일 계산
        # word_statistics 테이블에 row가 없으면 안 되므로, word_repository의 add_word에서 초기화되어야 함
        
        # 2-1. 기존 통계 가져오기
        sql_select_stat = "SELECT * FROM word_statistics WHERE word_id = ?"
        
        # 2-2. 통계 업데이트 SQL 준비
        correct_change = 1 if is_correct else 0
        incorrect_change = 0 if is_correct else 1
        
        sql_update_stat = f"""
        UPDATE word_statistics 
        SET 
            total_learning_count = total_learning_count + 1,
            correct_count = correct_count + {correct_change},
            incorrect_count = incorrect_count + {incorrect_change},
            updated_at = ?
        WHERE word_id = ?
        """
        
        try:
            with transaction() as conn:
                # 1. 이력 기록
                conn.execute(sql_record, (word_id, 1 if is_correct else 0, current_time, learning_mode))
                
                # 2. 통계 업데이트 (total_learning_count, correct_count, incorrect_count)
                conn.execute(sql_update_stat, (current_time, word_id))
                
                # 3. 숙련도(mastery_level) 및 다음 복습일(next_review_date) 계산 및 갱신
                self._update_mastery_and_review_date(conn, word_id, is_correct, current_time)

            app_logger.info(f"학습 기록 완료 (Word ID: {word_id}, Correct: {is_correct})")
            
        except Exception as e:
            app_logger.error(f"학습 기록 및 통계 업데이트 실패 (ID: {word_id}): {e}", exc_info=True)
            raise DatabaseError("학습 이력 저장에 실패했습니다.")
            
    def _update_mastery_and_review_date(self, conn, word_id: int, is_correct: bool, current_time: str):
        """
        단어 통계를 조회하고, 숙련도(Mastery Level)와 다음 복습일을 계산하여 업데이트합니다.
        (간격 반복 학습 시스템(SRS)의 핵심 로직)
        """
        # 통계 데이터를 다시 로드
        sql_select_stat = "SELECT total_learning_count, correct_count, mastery_level FROM word_statistics WHERE word_id = ?"
        cursor = conn.execute(sql_select_stat, (word_id,))
        stats = dict(cursor.fetchone())
        
        if not stats:
            app_logger.warning(f"Word ID {word_id}: 통계 데이터가 없습니다. 업데이트 건너뜁니다.")
            return

        total_count = stats['total_learning_count']
        correct_count = stats['correct_count']
        current_level = stats['mastery_level']
        
        # 1. 정확도 (Accuracy Rate) 계산
        accuracy_rate = (correct_count / total_count) if total_count > 0 else 0.0

        # 2. 숙련도 (Mastery Level) 계산 (단순화된 SRS 로직 적용)
        # - 정답: 숙련도 +1 또는 +2
        # - 오답: 숙련도 0으로 초기화
        
        new_level = current_level
        if is_correct:
            # 첫 학습이 성공적이면 +2 (빠른 진입), 이후 성공은 +1
            if total_count == 1:
                new_level = 2
            else:
                new_level += 1
        else:
            # 오답 시 숙련도 초기화 (다시 자주 봐야 함)
            new_level = 0
            
        # 최대 레벨은 10으로 제한
        new_level = min(new_level, 10)
        
        # 3. 다음 복습일 (Next Review Date) 계산
        # SRS 간격: 0일, 1일, 3일, 7일, 15일, 30일 ... (숙련도에 따른 간격 적용)
        # 1일 간격 = 100%, 2일 간격 = 200% 증가
        
        # 간격 배열 (Mastery Level 0부터 6까지의 복습 간격. 이후는 지수 증가)
        # [0, 1, 3, 7, 15, 30, 60] days
        srs_intervals = [0, 1, 3, 7, 15, 30, 60] 
        
        if new_level >= len(srs_intervals):
            # 6레벨 이상부터는 (레벨 - 6) * 30일로 간격 증가 (단순화)
            days_to_add = srs_intervals[-1] + (new_level - len(srs_intervals) + 1) * 30
        else:
            days_to_add = srs_intervals[new_level]
        
        # next_review_date = datetime('now', 'localtime', '+X days')
        next_review_date_sql = f"datetime(?, '+{days_to_add} days')"

        # 4. DB에 업데이트
        sql_final_update = f"""
        UPDATE word_statistics 
        SET 
            accuracy_rate = ?, 
            mastery_level = ?,
            next_review_date = {next_review_date_sql}
        WHERE word_id = ?
        """
        conn.execute(sql_final_update, (accuracy_rate, new_level, current_time, word_id))
        app_logger.debug(f"Word ID {word_id}: Mastery Level updated to {new_level}, Next Review in {days_to_add} days.")


    # --- 통계 및 리포트 조회 ---

    def get_today_learning_stats(self):
        """오늘의 학습 통계를 조회합니다."""
        sql = """
        SELECT 
            COUNT(record_id) AS total_today_records,
            SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) AS correct_today,
            SUM(CASE WHEN is_correct = 0 THEN 1 ELSE 0 END) AS incorrect_today
        FROM learning_records
        WHERE learning_date >= date('now', 'localtime')
        """
        try:
            with transaction() as conn:
                stats = dict(conn.execute(sql).fetchone())
                total = stats.get('total_today_records', 0)
                correct = stats.get('correct_today', 0)
                incorrect = stats.get('incorrect_today', 0)
                
                # 정확도 계산
                accuracy = (correct / total * 100) if total > 0 else 0.0
                
                return {
                    'total': total,
                    'correct': correct,
                    'incorrect': incorrect,
                    'accuracy': round(accuracy, 1)
                }
        except Exception as e:
            app_logger.error(f"오늘의 학습 통계 조회 실패: {e}")
            return {'total': 0, 'correct': 0, 'incorrect': 0, 'accuracy': 0.0}

    def get_overall_mastery_stats(self):
        """전체 단어의 숙련도 통계를 조회합니다."""
        sql = """
        SELECT 
            AVG(ws.mastery_level) AS avg_mastery,
            COUNT(w.word_id) AS total_words,
            SUM(CASE WHEN ws.mastery_level >= 7 THEN 1 ELSE 0 END) AS master_count
        FROM words w
        JOIN word_statistics ws ON w.word_id = ws.word_id
        WHERE w.deleted_at IS NULL
        """
        try:
            with transaction() as conn:
                stats = dict(conn.execute(sql).fetchone())
                return {
                    'avg_mastery': round(stats.get('avg_mastery', 0.0) or 0.0, 1),
                    'total_words': stats.get('total_words', 0),
                    'master_count': stats.get('master_count', 0)
                }
        except Exception as e:
            app_logger.error(f"전체 숙련도 통계 조회 실패: {e}")
            return {'avg_mastery': 0.0, 'total_words': 0, 'master_count': 0}

    def get_review_word_count(self):
        """오늘 복습할 단어의 수를 조회합니다."""
        sql = """
        SELECT 
            COUNT(w.word_id)
        FROM words w
        JOIN word_statistics ws ON w.word_id = ws.word_id
        WHERE w.deleted_at IS NULL
          AND ws.next_review_date <= date('now', 'localtime')
        """
        try:
            with transaction() as conn:
                count = conn.execute(sql).fetchone()[0]
                return count
        except Exception as e:
            app_logger.error(f"복습 대상 단어 수 조회 실패: {e}")
            return 0