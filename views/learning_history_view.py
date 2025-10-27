# views/learning_history_view.py (수정)

# ... (기존 임포트 유지) ...
from controllers.word_controller import WordController

class LearningHistoryView(QWidget):
    # ... (기존 __init__ 및 _setup_ui 유지) ...

    # ... (_load_mistake_words 함수 유지) ...

    def _start_mistake_review(self):
        """오답 노트 단어 목록으로 학습 모듈을 시작합니다. (5단계의 LearningView로 이동)"""
        # ... (기존 에러 처리 유지) ...
        if self.mistake_table.rowCount() == 0:
            QMessageBox.information(self, "정보", "복습할 오답 단어가 없습니다.")
            return

        # 1. 오답 단어 목록 추출
        mistake_words = []
        for row in range(self.mistake_table.rowCount()):
            word_id_item = self.mistake_table.item(row, 0)
            if word_id_item:
                try:
                    word_id = int(word_id_item.text())
                    # 단어 ID를 통해 전체 단어 데이터 로드 (학습 뷰에서 필요함)
                    word_data = self.word_controller.get_word_by_id(word_id)
                    if word_data:
                        mistake_words.append(word_data)
                except ValueError:
                    app_logger.error(f"오답 노트 테이블에서 잘못된 word_id 값 발견: {word_id_item.text()}")
        
        if not mistake_words:
            QMessageBox.information(self, "정보", "복습할 단어 데이터 로드에 실패했습니다.")
            return

        # 2. 메인 윈도우의 QTabWidget을 찾아 '학습하기' 탭으로 이동시킵니다.
        try:
            # LearningHistoryView의 부모(메인 탭 위젯)를 찾음 (tab_widget)
            tab_widget = self.parent().parent().parent() 
            
            # '학습하기' 탭 위젯 (LearningView) 찾기
            # main_window.py에서 LearningView는 인덱스 2에 추가됨
            learning_view = tab_widget.widget(2) 
            
            if hasattr(learning_view, '_start_learning'):
                # LearningView의 _start_learning 메서드를 호출하여 오답 단어 전달
                learning_view._start_learning(words_to_review=mistake_words)
                
                # '학습하기' 탭으로 전환
                tab_widget.setCurrentIndex(2) 
                
                QMessageBox.information(self, "복습 시작", f"{len(mistake_words)}개의 오답 단어로 복습을 시작합니다.")
            else:
                QMessageBox.critical(self, "오류", "학습 탭을 찾거나 시작 로직을 호출할 수 없습니다.")
                
        except Exception as e:
            app_logger.error(f"오답 노트 복습 시작 중 오류: {e}")
            QMessageBox.critical(self, "오류", "복습 모듈 시작에 실패했습니다.")