# controllers/settings_controller.py

from repositories.settings_repository import SettingsRepository
from repositories.word_repository import WordRepository
from utils.exceptions import ValidationError, DatabaseError
from config.logger_config import app_logger
import csv
import io

class SettingsController:
    """사용자 설정 및 데이터 백업/복원, CSV 입출력 관련 비즈니스 로직 처리"""

    def __init__(self):
        self.settings_repo = SettingsRepository()
        self.word_repo = WordRepository()

    # --- 설정 관리 ---

    def get_all_settings(self) -> dict:
        """모든 사용자 설정 값을 조회합니다."""
        return self.settings_repo.get_all_settings()

    def update_setting(self, key: str, value: str):
        """단일 설정 값을 업데이트합니다."""
        if not key or not value:
            raise ValidationError("설정 키와 값이 모두 필요합니다.")
        try:
            self.settings_repo.update_setting(key, value)
        except DatabaseError as e:
            app_logger.error(f"설정 업데이트 중 DB 오류: {e}")
            raise DatabaseError("설정 정보를 저장하는 데 실패했습니다.")
            
    # --- 데이터 관리 ---
    
    def backup_database(self, destination_path: str) -> str:
        """DB 파일을 백업합니다."""
        return self.settings_repo.backup_database(destination_path)
        
    def restore_database(self, source_path: str):
        """DB 파일을 복원합니다."""
        self.settings_repo.restore_database(source_path)

    def reset_all_data(self):
        """모든 단어 및 학습 기록을 초기화합니다."""
        self.settings_repo.reset_database()


    # --- CSV Import/Export ---
    
    def export_words_to_csv(self, file_path: str):
        """모든 단어를 CSV 파일로 내보냅니다."""
        try:
            words = self.word_repo.get_all_words()
            if not words:
                app_logger.info("내보낼 단어가 없습니다.")
                return

            # CSV 헤더 (단어 입력 시 필요한 최소한의 항목만 선택)
            fieldnames = [
                'english', 'korean', 'word_class', 
                'example_sentence', 'example_translation', 
                'pronunciation', 'difficulty_level', 'memo', 'is_favorite'
            ]
            
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                for word in words:
                    # 필요한 필드만 추출하여 기록
                    row = {key: word.get(key, '') for key in fieldnames}
                    writer.writerow(row)
                    
            app_logger.info(f"단어 {len(words)}개 CSV 내보내기 성공: {file_path}")
            
        except Exception as e:
            app_logger.error(f"CSV 내보내기 실패: {e}")
            raise Exception("CSV 파일로 단어를 내보내는 데 실패했습니다.")


    def import_words_from_csv(self, file_path: str) -> int:
        """CSV 파일에서 단어를 읽어와 DB에 추가합니다. (중복 단어는 건너뛰기)"""
        count = 0
        try:
            with open(file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                
                for row in reader:
                    data = {k.lower(): v.strip() for k, v in row.items() if v and k}

                    if not data.get('english') or not data.get('korean'):
                        app_logger.warning("CSV 행에서 필수 필드(english, korean) 누락. 건너뜀.")
                        continue
                        
                    # 중복 단어 체크
                    if self.word_repo.get_word_by_english(data['english']):
                        app_logger.debug(f"중복 단어 발견: {data['english']}. 건너뜀.")
                        continue
                        
                    # DB에 추가
                    try:
                        self.word_repo.add_word(data)
                        count += 1
                    except Exception as add_e:
                        app_logger.error(f"단어 추가 실패 ({data['english']}): {add_e}")
                        
            app_logger.info(f"CSV 가져오기 성공: {count}개 단어 추가됨.")
            return count
            
        except Exception as e:
            app_logger.error(f"CSV 가져오기 실패: {e}")
            raise Exception("CSV 파일에서 단어를 가져오는 데 실패했습니다.")