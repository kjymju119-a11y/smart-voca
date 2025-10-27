# controllers/word_controller.py (업데이트)

from repositories.word_repository import WordRepository
from repositories.word_set_repository import WordSetRepository
from utils.exceptions import ValidationError, DatabaseError
from config.logger_config import app_logger
# ... (기존 임포트 유지) ...

class WordController:
# ... (생략) ...

    def update_word(self, word_id: int, new_data: dict):
        """단어를 수정하고 세트 변경이 있을 경우 카운트를 업데이트합니다."""
        if not word_id:
            raise ValidationError("수정할 단어 ID가 누락되었습니다.")
        
        # 유효성 검증은 WordEditDialog에서 기본적인 필수 항목은 처리함
        
        old_set_id = self.word_repo.get_word_set_id(word_id)
        new_set_id = new_data.get('set_id')

        try:
            # 영어 단어는 수정하지 않으므로, new_data에서 제거 (Repository에서 처리)
            # new_data.pop('english', None) 
            
            self.word_repo.update_word(word_id, new_data)
            
            # 세트가 변경되었을 경우 카운트 업데이트
            if old_set_id != new_set_id:
                if old_set_id is not None:
                    self.set_repo.update_total_words_count(old_set_id)
                if new_set_id is not None:
                    self.set_repo.update_total_words_count(new_set_id)
            
        except DatabaseError as e:
            app_logger.error(f"단어 수정 중 DB 오류: {e}")
            raise DatabaseError(f"단어 수정 중 DB 오류 발생: {e.message}")

    def get_all_words(self) -> list:
        # ⬅️ 40행: 이 함수의 본문이 없었을 가능성이 높습니다.
        """모든 단어 목록을 조회합니다."""
        # 이 부분이 실제 코드였으나, 파일에 누락된 경우를 가정하여 pass로 임시 대체합니다.
        # 실제 로직을 넣어주거나, pass를 사용해야 합니다.
        return self.word_repo.get_all_words() # ⬅️ 기존 로직을 살리는 것이 가장 좋습니다.

    def get_word_by_id(self, word_id: int) -> dict:
        """ID로 단일 단어 정보를 조회합니다."""
        return self.word_repo.get_word_by_id(word_id) # ⬅️ 43행: 이전 함수의 블록 누락으로 여기서 오류 발생
        
# ... (나머지 코드 유지) ...