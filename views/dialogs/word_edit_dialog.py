# views/dialogs/word_edit_dialog.py

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, 
                             QLineEdit, QTextEdit, QComboBox, QSpinBox, 
                             QDialogButtonBox, QLabel, QMessageBox)
from PyQt5.QtCore import Qt
from controllers.word_controller import WordController
from utils.exceptions import ValidationError, DatabaseError

class WordEditDialog(QDialog):
    """단어 추가 또는 수정에 사용되는 다이얼로그"""

    def __init__(self, controller: WordController, word_data: dict = None, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.word_data = word_data # None이면 추가, dict이면 수정
        self.is_edit_mode = word_data is not None
        
        if self.is_edit_mode:
            self.setWindowTitle(f"단어 수정: {word_data.get('english', 'N/A')}")
        else:
            self.setWindowTitle("새 단어 추가")

        self.setFixedSize(500, 550)
        self._load_sets()
        self._setup_ui()
        self._load_data_to_form()

    def _load_sets(self):
        """콤보박스에 사용할 단어 세트 목록을 로드합니다."""
        try:
            # '전체 단어'를 제외한 세트 목록만 가져옵니다.
            self.sets = [s for s in self.controller.get_all_sets() if s['set_id'] is not None]
        except Exception:
            self.sets = []

    def _setup_ui(self):
        """폼 레이아웃을 설정합니다."""
        main_layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        
        # 1. 필수 입력 필드
        self.english_input = QLineEdit()
        self.korean_input = QLineEdit()
        form_layout.addRow(QLabel("<font color='red'>*</font> 영어 단어:"), self.english_input)
        form_layout.addRow(QLabel("<font color='red'>*</font> 한글 뜻:"), self.korean_input)
        
        # 2. 상세 정보
        self.word_class_combo = QComboBox()
        self.word_class_combo.addItems(["", "명사", "동사", "형용사", "부사", "전치사", "숙어", "기타"])
        
        self.difficulty_spinner = QSpinBox()
        self.difficulty_spinner.setRange(1, 5)
        self.difficulty_spinner.setValue(1) # 기본값 1
        
        self.set_combo = QComboBox()
        self.set_combo.addItem("미지정", None) # 세트 미지정 옵션
        for s in self.sets:
            self.set_combo.addItem(s['set_name'], s['set_id'])
            
        form_layout.addRow("품사:", self.word_class_combo)
        form_layout.addRow("난이도 (1~5):", self.difficulty_spinner)
        form_layout.addRow("단어 세트:", self.set_combo)
        
        # 3. 예문 및 메모
        self.example_sentence_input = QTextEdit()
        self.example_sentence_input.setFixedHeight(70)
        self.example_translation_input = QTextEdit()
        self.example_translation_input.setFixedHeight(70)
        self.memo_input = QTextEdit()
        self.memo_input.setFixedHeight(70)
        
        form_layout.addRow("예문:", self.example_sentence_input)
        form_layout.addRow("예문 해석:", self.example_translation_input)
        form_layout.addRow("메모:", self.memo_input)
        
        main_layout.addLayout(form_layout)
        
        # 4. 버튼 박스
        self.button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        main_layout.addWidget(self.button_box)

    def _load_data_to_form(self):
        """수정 모드일 때 기존 데이터를 폼에 로드합니다."""
        if not self.is_edit_mode:
            return

        data = self.word_data
        self.english_input.setText(data.get('english', ''))
        self.korean_input.setText(data.get('korean', ''))
        
        # 수정 시 영어 단어는 중복 검사를 건너뛰어야 하므로 비활성화 (권장)
        self.english_input.setReadOnly(True) 
        self.english_input.setStyleSheet("background-color: #f0f0f0;")
        
        # 콤보박스 초기값 설정
        word_class_index = self.word_class_combo.findText(data.get('word_class', ""))
        if word_class_index != -1:
            self.word_class_combo.setCurrentIndex(word_class_index)
        
        self.difficulty_spinner.setValue(data.get('difficulty_level', 1))
        
        set_id = data.get('set_id')
        set_index = self.set_combo.findData(set_id)
        if set_index != -1:
            self.set_combo.setCurrentIndex(set_index)
            
        self.example_sentence_input.setText(data.get('example_sentence', ''))
        self.example_translation_input.setText(data.get('example_translation', ''))
        self.memo_input.setText(data.get('memo', ''))

    def get_data(self) -> dict:
        """폼에서 입력된 데이터를 딕셔너리로 반환합니다."""
        
        # None 값을 처리 (빈 문자열은 None으로 변환)
        word_class = self.word_class_combo.currentText()
        word_class = word_class if word_class else None
        
        return {
            'english': self.english_input.text().strip(),
            'korean': self.korean_input.text().strip(),
            'word_class': word_class,
            'difficulty_level': self.difficulty_spinner.value(),
            'set_id': self.set_combo.currentData(), # None 또는 int
            'example_sentence': self.example_sentence_input.toPlainText() or None,
            'example_translation': self.example_translation_input.toPlainText() or None,
            'memo': self.memo_input.toPlainText() or None,
            # 수정 모드일 경우 ID 포함
            'word_id': self.word_data['word_id'] if self.is_edit_mode else None
        }