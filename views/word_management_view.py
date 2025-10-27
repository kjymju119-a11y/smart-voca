# views/word_management_view.py (업데이트)

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QHeaderView, 
                             QAbstractItemView, QLineEdit, QComboBox, 
                             QFormLayout, QGroupBox, QMessageBox, QTabWidget)
from PyQt5.QtCore import Qt, pyqtSignal
from config.logger_config import app_logger
from controllers.word_controller import WordController

class WordManagementView(QWidget):
    """'단어 관리' 탭의 UI와 단어 CRUD 기능을 담당합니다."""
    
    # 대시보드 업데이트를 위한 시그널
    data_changed = pyqtSignal()

    def __init__(self, controller: WordController):
        super().__init__()
        self.controller = controller
        self.sets = [] # 단어 세트 목록
        self._load_sets()
        self._setup_ui()
        self._load_data()
        app_logger.info("단어 관리 뷰 초기화 완료")

    def _load_sets(self):
        """단어 세트 목록을 로드합니다."""
        try:
            self.sets = self.controller.get_all_sets()
            # '전체 단어' 세트가 항상 첫 번째에 오도록 처리
            self.sets.insert(0, {'set_id': None, 'set_name': '--- 전체 단어 ---'}) 
        except Exception as e:
            app_logger.error(f"단어 세트 로드 실패: {e}")
            self.sets = [{'set_id': None, 'set_name': '--- 전체 단어 ---'}]


    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        
        # 1. 단어 목록 테이블 영역
        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(7)
        self.table_widget.setHorizontalHeaderLabels(
            ["ID", "영어 단어", "한글 뜻", "품사", "예문", "메모", "즐겨찾기"]
        )
        # 테이블 설정
        header = self.table_widget.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.Stretch) # 영어 단어 컬럼을 확장
        self.table_widget.setEditTriggers(QAbstractItemView.NoEditTriggers) # 수정 불가
        self.table_widget.setSelectionBehavior(QAbstractItemView.SelectRows) # 행 단위 선택
        self.table_widget.itemSelectionChanged.connect(self._load_selected_word_to_form)
        
        main_layout.addWidget(self.table_widget)
        
        # 2. 단어 입력/수정 폼 영역
        self.form_tab_widget = QTabWidget()
        
        # 2-1. 단어 CRUD 탭
        self.crud_tab = QWidget()
        self._setup_crud_form_ui(self.crud_tab)
        self.form_tab_widget.addTab(self.crud_tab, "단어 추가/수정")
        
        # 2-2. 세트 관리 탭 (3단계에서 구현)
        self.set_tab = QWidget()
        self.form_tab_widget.addTab(self.set_tab, "세트 관리") # 3단계에서 로직 구현
        
        main_layout.addWidget(self.form_tab_widget)
        
        # 초기 로드 시 세트 관리 로직도 호출
        self._setup_set_management_ui(self.set_tab) 


    def _setup_crud_form_ui(self, parent_widget):
        """단어 입력/수정 폼 UI 구성"""
        form_group = QGroupBox("단어 상세 정보")
        form_layout = QFormLayout(form_group)

        # UI 필드 정의
        self.word_id_input = QLineEdit() # hidden
        self.word_id_input.setVisible(False) 
        
        self.english_input = QLineEdit()
        self.korean_input = QLineEdit()
        self.word_class_combo = QComboBox()
        self.word_class_combo.addItems(["", "명사", "동사", "형용사", "부사", "전치사", "감탄사", "기타"])
        self.set_combo = QComboBox() # 세트 선택 콤보박스
        self._populate_set_combo(self.set_combo, exclude_all=True)

        # 폼에 필드 추가
        form_layout.addRow("영어 단어:", self.english_input)
        form_layout.addRow("한글 뜻:", self.korean_input)
        form_layout.addRow("품사:", self.word_class_combo)
        form_layout.addRow("단어 세트:", self.set_combo)
        
        # 예문, 메모는 간단하게 QLineEdit로 처리
        self.example_input = QLineEdit()
        self.memo_input = QLineEdit()
        form_layout.addRow("예문:", self.example_input)
        form_layout.addRow("메모:", self.memo_input)
        
        # 버튼 영역
        button_layout = QHBoxLayout()
        self.add_btn = QPushButton("✅ 단어 추가")
        self.update_btn = QPushButton("🔄 단어 수정")
        self.delete_btn = QPushButton("❌ 단어 삭제")
        self.clear_btn = QPushButton("새 단어 작성")

        self.add_btn.clicked.connect(self._add_word)
        self.update_btn.clicked.connect(self._update_word)
        self.delete_btn.clicked.connect(self._delete_word)
        self.clear_btn.clicked.connect(self._clear_form)
        
        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.update_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.clear_btn)

        form_layout.addRow(button_layout)
        
        parent_layout = QVBoxLayout(parent_widget)
        parent_layout.addWidget(form_group)
        parent_layout.addStretch(1)
        
        # 초기에는 수정/삭제 버튼 비활성화
        self.update_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)
        self.add_btn.setEnabled(True)

    def _setup_set_management_ui(self, parent_widget):
        """세트 관리 탭 UI 구성 (3단계 구현 예정)"""
        layout = QVBoxLayout(parent_widget)
        
        # 세트 추가/삭제 그룹
        set_group = QGroupBox("단어 세트 관리")
        set_layout = QFormLayout(set_group)
        
        self.new_set_name_input = QLineEdit()
        self.add_set_btn = QPushButton("➕ 새 세트 추가")
        self.add_set_btn.clicked.connect(self._add_set) # 3단계 로직 연결
        
        set_layout.addRow("새 세트 이름:", self.new_set_name_input)
        set_layout.addRow(self.add_set_btn)

        # 세트 삭제
        self.delete_set_combo = QComboBox()
        self._populate_set_combo(self.delete_set_combo, exclude_all=True)
        self.delete_set_btn = QPushButton("🗑️ 세트 삭제")
        self.delete_set_btn.setStyleSheet("background-color: #F08080;")
        self.delete_set_btn.clicked.connect(self._delete_set) # 3단계 로직 연결
        
        set_layout.addRow("삭제할 세트 선택:", self.delete_set_combo)
        set_layout.addRow(self.delete_set_btn)
        
        layout.addWidget(set_group)
        layout.addStretch(1)


    def _populate_set_combo(self, combo_box: QComboBox, exclude_all: bool = False):
        """단어 세트 콤보박스에 데이터를 채웁니다."""
        combo_box.clear()
        
        sets_to_display = self.sets if not exclude_all else [s for s in self.sets if s['set_id'] is not None]
        
        for s in sets_to_display:
            combo_box.addItem(s['set_name'], s['set_id'])


    # --- 데이터 로드 및 표시 ---
    
    def _load_data(self):
        """단어 목록을 로드하여 테이블에 표시합니다."""
        app_logger.info("단어 목록 로드 시작")
        try:
            words = self.controller.get_all_words()
            self.table_widget.setRowCount(len(words))
            
            for row, word in enumerate(words):
                # 단어 목록 테이블에 데이터 삽입
                self.table_widget.setItem(row, 0, QTableWidgetItem(str(word['word_id'])))
                self.table_widget.setItem(row, 1, QTableWidgetItem(word['english']))
                self.table_widget.setItem(row, 2, QTableWidgetItem(word['korean']))
                self.table_widget.setItem(row, 3, QTableWidgetItem(word['word_class'] if word['word_class'] else ''))
                self.table_widget.setItem(row, 4, QTableWidgetItem(word['example_sentence'] if word['example_sentence'] else ''))
                self.table_widget.setItem(row, 5, QTableWidgetItem(word['memo'] if word['memo'] else ''))
                self.table_widget.setItem(row, 6, QTableWidgetItem("★" if word['is_favorite'] == 1 else " "))
                
            self.table_widget.resizeColumnsToContents()
            app_logger.info(f"단어 {len(words)}개 테이블에 로드 완료")
            
        except Exception as e:
            app_logger.error(f"단어 목록 로드 실패: {e}")
            QMessageBox.critical(self, "오류", "단어 목록을 불러오는 데 실패했습니다.")


    def _load_selected_word_to_form(self):
        """테이블에서 선택된 단어를 폼에 로드합니다."""
        selected_items = self.table_widget.selectedItems()
        if not selected_items:
            self._clear_form()
            return
            
        try:
            row = selected_items[0].row()
            word_id = self.table_widget.item(row, 0).text()
            
            # DB에서 단어 상세 정보 조회
            word_data = self.controller.get_word_by_id(int(word_id))

            if word_data:
                self.word_id_input.setText(str(word_data['word_id']))
                self.english_input.setText(word_data['english'])
                self.korean_input.setText(word_data['korean'])
                self.example_input.setText(word_data['example_sentence'] if word_data.get('example_sentence') else '')
                self.memo_input.setText(word_data['memo'] if word_data.get('memo') else '')
                
                # 품사 콤보박스 설정
                index = self.word_class_combo.findText(word_data['word_class'] if word_data.get('word_class') else "")
                if index != -1: self.word_class_combo.setCurrentIndex(index)
                
                # 세트 콤보박스 설정
                set_id = word_data.get('set_id')
                index = self.set_combo.findData(set_id)
                if index != -1: self.set_combo.setCurrentIndex(index)
                
                # 버튼 상태 변경
                self.update_btn.setEnabled(True)
                self.delete_btn.setEnabled(True)
                self.add_btn.setEnabled(False)
                
        except Exception as e:
            app_logger.error(f"선택 단어 로드 중 오류: {e}")
            QMessageBox.critical(self, "오류", "선택된 단어 정보를 불러오는 데 실패했습니다.")


    def _clear_form(self):
        """입력 폼을 초기화하고 버튼 상태를 추가 모드로 설정합니다."""
        self.word_id_input.clear()
        self.english_input.clear()
        self.korean_input.clear()
        self.word_class_combo.setCurrentIndex(0)
        self.set_combo.setCurrentIndex(0)
        self.example_input.clear()
        self.memo_input.clear()
        
        self.update_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)
        self.add_btn.setEnabled(True)
        self.table_widget.clearSelection()


    # --- CRUD 이벤트 핸들러 ---

    def _get_word_data_from_form(self):
        """폼에서 데이터를 추출하여 딕셔너리로 반환합니다."""
        set_id = self.set_combo.currentData()
        
        data = {
            'english': self.english_input.text().strip(),
            'korean': self.korean_input.text().strip(),
            'word_class': self.word_class_combo.currentText().strip(),
            'example_sentence': self.example_input.text().strip(),
            'memo': self.memo_input.text().strip(),
            'set_id': set_id if set_id else None # 세트 ID가 None이면 None
        }
        return data


    def _add_word(self):
        """새 단어를 추가합니다."""
        data = self._get_word_data_from_form()
        
        if not data['english'] or not data['korean']:
            QMessageBox.warning(self, "입력 오류", "영어 단어와 한글 뜻은 필수 입력 항목입니다.")
            return

        try:
            self.controller.add_word(data)
            QMessageBox.information(self, "성공", "새 단어가 성공적으로 추가되었습니다.")
            self._reload_view_after_change()
            
        except Exception as e:
            app_logger.error(f"단어 추가 실패: {e}")
            QMessageBox.critical(self, "오류", f"단어 추가에 실패했습니다. (중복 또는 DB 오류)")


    def _update_word(self):
        """선택된 단어를 수정합니다."""
        word_id_text = self.word_id_input.text()
        if not word_id_text:
            QMessageBox.warning(self, "오류", "수정할 단어가 선택되지 않았습니다.")
            return

        data = self._get_word_data_from_form()
        word_id = int(word_id_text)
        
        if not data['english'] or not data['korean']:
            QMessageBox.warning(self, "입력 오류", "영어 단어와 한글 뜻은 필수 입력 항목입니다.")
            return
            
        try:
            self.controller.update_word(word_id, data)
            QMessageBox.information(self, "성공", "단어가 성공적으로 수정되었습니다.")
            self._reload_view_after_change()
            
        except Exception as e:
            app_logger.error(f"단어 수정 실패 (ID: {word_id}): {e}")
            QMessageBox.critical(self, "오류", f"단어 수정에 실패했습니다. (DB 오류)")


    def _delete_word(self):
        """선택된 단어를 삭제합니다."""
        word_id_text = self.word_id_input.text()
        if not word_id_text:
            QMessageBox.warning(self, "오류", "삭제할 단어가 선택되지 않았습니다.")
            return

        reply = QMessageBox.question(self, '삭제 확인', 
                                     f"단어 ID {word_id_text}를 정말 삭제하시겠습니까?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            word_id = int(word_id_text)
            try:
                self.controller.delete_word(word_id)
                QMessageBox.information(self, "성공", "단어가 성공적으로 삭제되었습니다.")
                self._reload_view_after_change()
                
            except Exception as e:
                app_logger.error(f"단어 삭제 실패 (ID: {word_id}): {e}")
                QMessageBox.critical(self, "오류", "단어 삭제에 실패했습니다.")


    def _reload_view_after_change(self):
        """데이터 변경 후 뷰를 새로고침하고 시그널을 발생시킵니다."""
        self._load_sets() # 세트 목록 새로고침
        self._load_data() # 단어 목록 새로고침
        self._clear_form() # 폼 초기화
        self.data_changed.emit() # 대시보드 업데이트 시그널 발생

    # --- 3단계: 세트 관리 핸들러 (뼈대만 구현) ---
    def _add_set(self):
        """새 단어 세트를 추가합니다. (3단계에서 완성)"""
        set_name = self.new_set_name_input.text().strip()
        if not set_name:
            QMessageBox.warning(self, "경고", "세트 이름을 입력하세요.")
            return

        try:
            self.controller.add_word_set(set_name)
            QMessageBox.information(self, "성공", f"단어 세트 '{set_name}'가 추가되었습니다.")
            self._reload_view_after_change()
            self.new_set_name_input.clear()
        except Exception as e:
            QMessageBox.critical(self, "오류", f"세트 추가 실패: {e}")
            
    def _delete_set(self):
        """단어 세트를 삭제합니다. (3단계에서 완성)"""
        set_id = self.delete_set_combo.currentData()
        set_name = self.delete_set_combo.currentText()
        if not set_id:
            QMessageBox.warning(self, "경고", "삭제할 세트를 선택하세요.")
            return

        reply = QMessageBox.question(self, '삭제 확인', 
                                     f"단어 세트 '{set_name}'를 삭제하시겠습니까? 세트의 단어들은 세트 정보가 해제됩니다.",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                self.controller.delete_word_set(set_id)
                QMessageBox.information(self, "성공", f"단어 세트 '{set_name}'가 삭제되었습니다.")
                self._reload_view_after_change()
            except Exception as e:
                QMessageBox.critical(self, "오류", f"세트 삭제 실패: {e}")