# views/learning_view.py (수정)

# ... (기존 임포트 유지) ...
from .learning_card_widget import LearningCardWidget 
# ... (기존 pyqtSignal 유지) ...

class LearningView(QWidget):
    # ... (기존 data_changed 시그널, __init__ 및 _load_sets 유지) ...

    def _setup_ui(self):
        # ... (기존 UI 설정 유지) ...
        
        # 1. 학습 설정 영역
        # ... (설정 UI 구성 및 start_learning_btn 연결 유지) ...
        self.start_learning_btn.clicked.connect(self._start_learning) # ⬅️ 버튼 연결

        # 2. 학습 진행 영역
        # ... (self.progress_label, self.card_widget 설정 유지) ...
        
        # ⬇️ LearningCardWidget의 시그널 연결
        self.card_widget.result_recorded.connect(self._record_and_advance) 
        
        # 3. 레이아웃 추가
        # ... (레이아웃 구성 유지) ...

    def _start_learning(self, words_to_review=None):
        """
        학습 설정을 기반으로 학습 큐를 생성하고 시작합니다.
        words_to_review가 None이 아니면 (오답노트 복습 시) 해당 단어들을 사용합니다.
        """
        if words_to_review:
            # 오답노트에서 넘어온 경우
            self.current_learning_words = words_to_review
            app_logger.info(f"오답노트 복습 시작: {len(words_to_review)} 단어")
        else:
            # 일반 학습 시작인 경우, UI 설정에서 값 가져오기
            set_id = self.set_combo.currentData()
            count = self.count_spin.value()
            difficulty = self.difficulty_combo.currentIndex() + 1 # 1부터 시작
            
            app_logger.info(f"학습 시작 설정: Set ID={set_id}, Count={count}, Difficulty={difficulty}")
            
            try:
                self.current_learning_words = self.learning_controller.generate_learning_queue(
                    set_id=set_id, 
                    count=count, 
                    difficulty=difficulty
                )
            except Exception as e:
                app_logger.error(f"학습 큐 생성 오류: {e}")
                QMessageBox.critical(self, "오류", f"학습 단어를 불러오는 데 실패했습니다: {e}")
                return

        if not self.current_learning_words:
            QMessageBox.information(self, "정보", "선택된 조건에 맞는 학습할 단어가 없습니다.")
            return

        self.current_word_index = 0
        self._show_learning_stage()
        self._update_progress()
        self._load_current_word()

    def _show_learning_stage(self):
        """학습 설정 화면을 숨기고 학습 진행 화면을 표시합니다."""
        self.setting_area.hide()
        self.learning_area.show()
        self.data_changed.emit() # 대시보드 업데이트

    def _update_progress(self):
        """학습 진행률 레이블을 업데이트합니다."""
        total = len(self.current_learning_words)
        current = self.current_word_index + 1
        
        if total > 0 and current <= total:
            self.progress_label.setText(f"진행 상황: {current}/{total}")
        else:
            self.progress_label.setText("진행 상황: 0/0")


    def _load_current_word(self):
        """현재 인덱스의 단어를 카드 위젯에 로드합니다."""
        if self.current_word_index < len(self.current_learning_words):
            current_word = self.current_learning_words[self.current_word_index]
            self.card_widget.set_word_data(current_word)
            app_logger.debug(f"현재 단어 로드됨: {current_word.get('english')}")
        else:
            self._finish_learning()

    def _next_word(self):
        """다음 단어로 인덱스를 증가시키고 단어를 로드합니다."""
        self.current_word_index += 1
        self._update_progress()
        self._load_current_word()


    def _record_and_advance(self, is_correct: bool):
        """학습 결과를 기록하고 다음 단어로 이동합니다."""
        if self.current_word_index < len(self.current_learning_words):
            current_word = self.current_learning_words[self.current_word_index]
            word_id = current_word.get('word_id')
            
            try:
                # 학습 기록 (4단계에서 구현한 핵심 로직 호출)
                self.learning_controller.record_learning_result(
                    word_id=word_id, 
                    is_correct=is_correct, 
                    learning_mode='flashcard'
                )
                
                app_logger.info(f"단어 학습 기록됨 (ID: {word_id}, Correct: {is_correct})")
                
            except Exception as e:
                app_logger.error(f"학습 기록 중 오류 발생: {e}")
                QMessageBox.warning(self, "오류", "학습 기록 저장에 실패했습니다. 다음 단어로 이동합니다.")
            
            # 다음 단어로 이동
            self.data_changed.emit() # 대시보드 업데이트 요청
            self._next_word()

    def _finish_learning(self):
        """학습 완료 후 처리"""
        self.card_widget.set_word_data(None)
        self.progress_label.setText("✨ 학습 완료!")
        
        # 완료 메시지 박스 표시 후 설정 화면으로 전환
        QMessageBox.information(self, "학습 완료", "오늘의 학습을 완료했습니다. 대시보드를 확인하세요.")
        self.current_learning_words = []
        self.current_word_index = -1
        self.learning_area.hide()
        self.setting_area.show()