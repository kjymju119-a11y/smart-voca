# controllers/learning_controller.py

from repositories.learning_repository import LearningRepository
from repositories.word_repository import WordRepository
from utils.exceptions import ValidationError, DatabaseError
from config.logger_config import app_logger

class LearningController:
    """학습 기록, 통계, 학습 큐 관리를 위한 비즈니스 로직 처리"""

    def __init__(self):
        self.learning_repo = LearningRepository()
        self.word_repo = WordRepository()

    # --- 학습 기록 및 통계 ---

    def record_learning_result(self, word_id: int, is_correct: bool, learning_mode: str = 'quiz'):
        """단어 학습 결과를 기록하고 통계를 업데이트합니다."""
        if not word_id:
            raise ValidationError("단어 ID가 누락되었습니다.")
            
        try:
            self.learning_repo.record_learning(word_id, is_correct, learning_mode)
        except DatabaseError as e:
            app_logger.error(f"학습 기록 중 DB 오류: {e}")
            raise DatabaseError(f"학습 결과를 저장하는 데 실패했습니다.")

    def get_learning_stats(self) -> dict:
        """오늘의 학습 통계 및 전체 숙련도 통계를 통합하여 반환합니다."""
        try:
            today_stats = self.learning_repo.get_today_learning_stats()
            overall_stats = self.learning_repo.get_overall_mastery_stats()
            review_count = self.learning_repo.get_review_word_count()

            return {
                'today': today_stats,
                'overall': overall_stats,
                'review_count': review_count
            }
        except DatabaseError as e:
            app_logger.error(f"통계 조회 중 DB 오류: {e}")
            # 오류 발생 시 기본값 반환
            return {
                'today': {'total': 0, 'correct': 0, 'incorrect': 0, 'accuracy': 0.0},
                'overall': {'avg_mastery': 0.0, 'total_words': 0, 'master_count': 0},
                'review_count': 0
            }

    # --- 학습 큐 (출제할 단어 목록) 생성 (MVP) ---

    def get_words_for_learning(self, count: int = 20, set_id: int = None, difficulty: int = None) -> list:
        """
        학습(암기)용 단어 목록을 생성합니다. (MVP: '다음 복습일'이 지난 단어 우선 순차 추출)
        """
        sql = """
        SELECT 
            w.*, ws.mastery_level, ws.next_review_date 
        FROM words w
        LEFT JOIN word_statistics ws ON w.word_id = ws.word_id
        WHERE w.deleted_at IS NULL
        """
        params = []
        
        # 1. 세트 필터링
        if set_id is not None:
            sql += " AND w.set_id = ?"
            params.append(set_id)
        
        # 2. 난이도 필터링
        if difficulty is not None and 1 <= difficulty <= 5:
            sql += " AND w.difficulty_level = ?"
            params.append(difficulty)

        # 3. 정렬 기준: 다음 복습일이 지나거나 (next_review_date <= date('now')),
        #    학습 통계가 없는 (next_review_date IS NULL) 단어를 우선으로 정렬 (SRS 기반)
        sql += " ORDER BY CASE WHEN ws.next_review_date <= date('now', 'localtime') OR ws.next_review_date IS NULL THEN 0 ELSE 1 END, ws.next_review_date ASC, w.english ASC"
        
        # 4. 제한
        sql += " LIMIT ?"
        params.append(count)
        
        try:
            with self.word_repo.db_manager.get_connection() as conn:
                cursor = conn.execute(sql, tuple(params))
                words = [dict(row) for row in cursor.fetchall()]
                app_logger.info(f"학습 큐 생성: {len(words)}개 단어 로드됨")
                return words
        except Exception as e:
            app_logger.error(f"학습 단어 목록 조회 실패: {e}")
            raise DatabaseError("학습 단어 목록을 불러오는 데 실패했습니다.")