# views/learning_card_widget.py (수정)

# ... (기존 임포트 유지) ...
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QCursor
from config.logger_config import app_logger

class LearningCardWidget(QFrame):
    # ... (기존 시그널 및 __init__ 유지) ...
    
    # ⬇️ 새로운 시그널: 정답/오답 버튼 클릭 시 LearningView로 시그널 전달
    result_recorded = pyqtSignal(bool) # True: 정답, False: 오답

    def __init__(self, parent=None):
        super().__init__(parent)
        self.word_data = None
        self.is_showing_front = True 
        
        # ... (기존 setFrameShape, setLineWidth, setStyleSheet, setSizePolicy 유지) ...
        
        self._setup_ui()
        
    def _setup_ui(self):
        # ... (기존 카드 내부 UI 구성 유지) ...
        
        # 4. 정답/오답 버튼 프레임 (초기 숨김)
        self.button_frame = QFrame()
        self.button_layout = QHBoxLayout(self.button_frame)
        self.button_layout.setContentsMargins(0, 0, 0, 0)
        
        # 4-1. 오답 버튼
        self.incorrect_btn = QPushButton("❌ 오답")
        self.incorrect_btn.setStyleSheet("background-color: #CD5C5C; color: white; padding: 10px; border-radius: 5px;")
        self.incorrect_btn.setFont(QFont("Arial", 14, QFont.Bold))
        self.incorrect_btn.clicked.connect(lambda: self._handle_result(False)) # ⬅️ 연결
        
        # 4-2. 정답 버튼
        self.correct_btn = QPushButton("⭕ 정답")
        self.correct_btn.setStyleSheet("background-color: #2E8B57; color: white; padding: 10px; border-radius: 5px;")
        self.correct_btn.setFont(QFont("Arial", 14, QFont.Bold))
        self.correct_btn.clicked.connect(lambda: self._handle_result(True)) # ⬅️ 연결
        
        self.button_layout.addWidget(self.incorrect_btn)
        self.button_layout.addWidget(self.correct_btn)
        self.button_frame.hide() # 처음엔 숨김
        
        self.main_layout.addWidget(self.button_frame, alignment=Qt.AlignCenter)

    # ... (_show_front, _show_back 함수 유지) ...
    
    def flip_card(self):
        """카드를 앞면/뒷면으로 전환하고 버튼 표시 상태를 변경합니다."""
        if not self.word_data:
            return

        if self.is_showing_front:
            # 앞면 -> 뒷면 (뜻 확인)
            self._show_back()
            self.button_frame.show()
            self.flip_btn.setText("다음 단어 ➔") 
            self.card_flipped.emit(True) # 버튼 노출 시그널
        else:
            # 뒷면 -> 다음 단어 요청
            # 이 로직은 이제 사용되지 않습니다. (정답/오답 버튼이 시그널을 보냄)
            pass
            
        self.is_showing_front = not self.is_showing_front
        
    def _handle_result(self, is_correct: bool):
        """정답/오답 버튼 클릭 처리"""
        if not self.word_data:
            return
            
        self.result_recorded.emit(is_correct) # ⬅️ LearningView에 결과 전달
        
        # 결과 기록 후 바로 다음 단어의 앞면을 보여주도록 상태 초기화
        self.button_frame.hide()
        self.is_showing_front = True 
        self.flip_btn.setText("뜻 확인")
        self.card_flipped.emit(False) # 버튼 숨김 시그널

    def set_word_data(self, word_data: dict or None):
        """카드에 표시할 단어 데이터를 설정합니다."""
        self.word_data = word_data
        self.is_showing_front = True
        
        if word_data:
            self._show_front()
            self.flip_btn.setText("뜻 확인")
            self.flip_btn.show()
            self.button_frame.hide()
        else:
            # 학습 완료 또는 단어 없음 상태
            self.content_label.setText("<h2>학습 완료!</h2><p>다시 시작하려면 설정을 변경하세요.</p>")
            self.example_label.setText("")
            self.flip_btn.hide()
            self.button_frame.hide()