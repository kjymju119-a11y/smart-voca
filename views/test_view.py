# views/test_view.py (수정)

# ... (기존 임포트 유지) ...
from PyQt5.QtCore import Qt, pyqtSignal

class TestView(QWidget):
    # ... (기존 data_changed 시그널 및 __init__ 유지) ...

    def _setup_ui(self):
        # ... (기존 UI 설정 및 QStackedWidget(test_area) 설정 유지) ...
        
        # 1. 시험 설정 화면 (인덱스 0)
        # ... (시험 설정 UI 구성 및 start_test_btn 연결 유지) ...
        self.start_test_btn.clicked.connect(self._start_test) # ⬅️ 버튼 연결
        
        # 2. 시험 진행 화면 (인덱스 1)
        self.test_progress_widget = QWidget()
        self._setup_test_progress_ui(self.test_progress_widget) # ⬅️ 새 함수 호출
        self.test_area.addWidget(self.test_progress_widget)
        
        # 3. 시험 결과 화면 (인덱스 2)
        self.test_result_widget = QWidget()
        self._setup_test_result_ui(self.test_result_widget) # ⬅️ 새 함수 호출
        self.test_area.addWidget(self.test_result_widget)
        
        main_layout.addWidget(self.test_area)

    def _setup_test_progress_ui(self, parent_widget: QWidget):
        """시험 진행 단계의 UI를 설정합니다. (Stage 2)"""
        layout = QVBoxLayout(parent_widget)
        layout.setAlignment(Qt.AlignCenter)
        
        # 2-1. 진행 상황 표시
        self.test_progress_label = QLabel("문제 0/0")
        self.test_progress_label.setFont(QFont("Arial", 12))
        layout.addWidget(self.test_progress_label, alignment=Qt.AlignCenter)
        
        # 2-2. 문제 (한국어 뜻)
        self.question_label = QLabel("<h1>여기에 한국어 뜻이 표시됩니다.</h1>")
        self.question_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.question_label, alignment=Qt.AlignCenter)
        
        # 2-3. 사용자 입력 필드 (정답: 영어 단어)
        self.answer_input = QLineEdit()
        self.answer_input.setPlaceholderText("여기에 정답 (영어 단어)을 입력하세요.")
        self.answer_input.setFont(QFont("Arial", 16))
        self.answer_input.setAlignment(Qt.AlignCenter)
        self.answer_input.setMaxLength(50)
        self.answer_input.returnPressed.connect(self._check_answer) # ⬅️ 엔터 키 연결
        layout.addWidget(self.answer_input)
        
        # 2-4. 정답 확인 버튼
        self.check_answer_btn = QPushButton("정답 확인 / 다음 문제")
        self.check_answer_btn.setStyleSheet("background-color: #4682B4; color: white; padding: 10px; border-radius: 5px;")
        self.check_answer_btn.setFont(QFont("Arial", 14, QFont.Bold))
        self.check_answer_btn.clicked.connect(self._check_answer) # ⬅️ 버튼 연결
        layout.addWidget(self.check_answer_btn)

    def _setup_test_result_ui(self, parent_widget: QWidget):
        """시험 결과 단계의 UI를 설정합니다. (Stage 3)"""
        layout = QVBoxLayout(parent_widget)
        layout.setAlignment(Qt.AlignTop)
        
        layout.addWidget(QLabel("<h1>🎉 시험 결과</h1>"), alignment=Qt.AlignCenter)
        
        self.final_score_label = QLabel("<h2>총점: 0 점</h2>")
        self.final_score_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.final_score_label, alignment=Qt.AlignCenter)
        
        self.result_summary_label = QLabel("맞은 개수: 0 / 틀린 개수: 0")
        self.result_summary_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.result_summary_label, alignment=Qt.AlignCenter)

        # 오답 단어 목록 표시를 위한 위젯 (미구현 상태로 뼈대만)
        self.mistake_list_label = QLabel("<h2>오답 목록:</h2>")
        layout.addWidget(self.mistake_list_label)
        
        # 버튼 영역
        button_layout = QHBoxLayout()
        restart_btn = QPushButton("다시 시험 보기")
        restart_btn.clicked.connect(self._start_test_setting)
        
        dashboard_btn = QPushButton("대시보드로 돌아가기")
        dashboard_btn.clicked.connect(lambda: self.parent().parent().parent().setCurrentIndex(0)) # 메인 윈도우의 탭 위젯 인덱스 0 (대시보드)으로 이동

        button_layout.addWidget(restart_btn)
        button_layout.addWidget(dashboard_btn)
        layout.addLayout(button_layout)
        
        layout.addStretch(1)


    def _start_test_setting(self):
        """시험 설정 화면 (인덱스 0)으로 전환하고 상태를 초기화합니다."""
        self.test_area.setCurrentIndex(0)
        self.test_words = []
        self.current_question_index = -1
        self.correct_answers = 0
        self.incorrect_answers = 0
        self.test_results = []
        app_logger.info("시험 상태 초기화 완료 (설정 화면으로 복귀)")

    def _start_test(self):
        """시험 시작"""
        set_id = self.set_combo.currentData()
        count = self.count_spin.value()
        difficulty = self.difficulty_combo.currentIndex() + 1
        
        try:
            # 학습 컨트롤러의 큐 생성 로직 재활용 (랜덤 순서)
            self.test_words = self.learning_controller.generate_learning_queue(
                set_id=set_id, 
                count=count, 
                difficulty=difficulty
            )
        except Exception as e:
            QMessageBox.critical(self, "오류", f"시험 단어를 불러오는 데 실패했습니다: {e}")
            return
            
        if not self.test_words:
            QMessageBox.information(self, "정보", "선택된 조건에 맞는 시험을 볼 단어가 없습니다.")
            return

        self.current_question_index = 0
        self.correct_answers = 0
        self.incorrect_answers = 0
        self.test_results = []

        self._next_question() # 첫 문제 로드
        self.test_area.setCurrentIndex(1) # 시험 진행 화면으로 전환

    def _next_question(self):
        """다음 문제를 로드하거나 시험을 종료합니다."""
        if self.current_question_index < len(self.test_words):
            # 다음 문제 로드
            current_word = self.test_words[self.current_question_index]
            korean_meaning = current_word.get('korean', '뜻 없음')
            
            self.test_progress_label.setText(f"문제 {self.current_question_index + 1}/{len(self.test_words)}")
            self.question_label.setText(f"<h1>{korean_meaning}</h1>")
            self.answer_input.clear()
            self.answer_input.setEnabled(True)
            self.check_answer_btn.setEnabled(True)
            self.answer_input.setFocus()
            
            app_logger.debug(f"문제 {self.current_question_index + 1} 로드됨: {korean_meaning}")

        else:
            # 시험 종료
            self._finish_test()

    def _check_answer(self):
        """사용자 답을 체크하고 결과를 기록합니다."""
        if self.current_question_index >= len(self.test_words):
            return # 이미 시험 종료

        user_answer = self.answer_input.text().strip().lower()
        current_word = self.test_words[self.current_question_index]
        correct_answer = current_word.get('english', '').strip().lower()
        word_id = current_word.get('word_id')
        
        # 정답 여부 체크
        is_correct = (user_answer == correct_answer)
        
        # 1. UI 피드백
        style = "background-color: #E0E0E0;"
        if is_correct:
            self.correct_answers += 1
            style = "background-color: #E6FFE6; border: 2px solid #2E8B57;"
            QMessageBox.information(self, "정답", f"정답입니다! ({correct_answer})", QMessageBox.Ok)
        else:
            self.incorrect_answers += 1
            style = "background-color: #FFE6E6; border: 2px solid #CD5C5C;"
            QMessageBox.warning(self, "오답", f"틀렸습니다! 정답: {correct_answer}", QMessageBox.Ok)
            
        self.answer_input.setStyleSheet(style)
        self.answer_input.setEnabled(False) # 입력 비활성화
        self.check_answer_btn.setEnabled(False) # 버튼 비활성화

        # 2. 결과 저장
        self.test_results.append({
            'word': current_word,
            'user_answer': user_answer,
            'is_correct': is_correct
        })
        
        # 3. 학습 기록 (4단계 로직 재사용)
        try:
            self.learning_controller.record_learning_result(
                word_id=word_id, 
                is_correct=is_correct, 
                learning_mode='test' # 모드 'test'로 기록
            )
            self.data_changed.emit() # 대시보드 업데이트
        except Exception as e:
            app_logger.error(f"시험 결과 기록 중 오류: {e}")
            
        # 4. 잠시 후 다음 문제로 이동
        from PyQt5.QtCore import QTimer
        # 0.5초 대기 후 다음 문제로 이동 (UI 피드백 확인 시간)
        QTimer.singleShot(500, self._reset_and_move_to_next)

    def _reset_and_move_to_next(self):
        """입력 필드 스타일 초기화 및 다음 문제로 이동"""
        self.answer_input.setStyleSheet("") # 스타일 초기화
        self.current_question_index += 1
        self._next_question() # ⬅️ 인덱스 증가 후 다음 문제 로드

    def _finish_test(self):
        """시험 완료 후 결과 화면 표시"""
        self.test_area.setCurrentIndex(2) # 결과 화면으로 전환 (인덱스 2)
        
        total_questions = len(self.test_results)
        score = (self.correct_answers / total_questions * 100) if total_questions > 0 else 0
        
        self.final_score_label.setText(f"<h2>총점: {score:.1f} 점</h2>")
        self.result_summary_label.setText(f"맞은 개수: {self.correct_answers} / 틀린 개수: {self.incorrect_answers}")
        
        # 오답 목록 생성 및 표시 (간단히)
        mistakes = [r['word']['english'] for r in self.test_results if not r['is_correct']]
        if mistakes:
            mistake_text = "<p>틀린 단어: " + ", ".join(mistakes) + "</p>"
        else:
            mistake_text = "<p>틀린 단어가 없습니다. 훌륭해요! 👍</p>"
            
        self.mistake_list_label.setText("<h2>오답 목록:</h2>" + mistake_text)
        
        app_logger.info(f"시험 완료. 정답률: {score:.1f}%")