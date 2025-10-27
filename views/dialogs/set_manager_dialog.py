# views/dialogs/set_manager_dialog.py

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QListWidget, 
                             QListWidgetItem, QLineEdit, QPushButton, 
                             QDialogButtonBox, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal
from controllers.word_controller import WordController
from utils.exceptions import ValidationError, DatabaseError

class SetManagerDialog(QDialog):
    """단어 세트 추가, 수정, 삭제를 관리하는 다이얼로그"""
    
    # 세트 변경 시 WordManagementView에 알리기 위한 시그널
    set_data_changed = pyqtSignal()

    def __init__(self, controller: WordController, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setWindowTitle("단어 세트 관리")
        self.setFixedSize(450, 400)
        
        self._setup_ui()
        self._load_sets()

    def _setup_ui(self):
        """UI 컴포넌트 설정"""
        main_layout = QVBoxLayout(self)
        
        # 1. 세트 목록 표시 영역
        self.set_list_widget = QListWidget()
        self.set_list_widget.setSelectionMode(QListWidget.SingleSelection)
        self.set_list_widget.itemSelectionChanged.connect(self._toggle_edit_delete_buttons)
        main_layout.addWidget(self.set_list_widget)

        # 2. 추가/수정 입력 영역
        input_layout = QHBoxLayout()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("새 세트 이름 또는 수정할 이름")
        
        self.add_btn = QPushButton("추가")
        self.add_btn.clicked.connect(self._handle_add_set)
        
        self.edit_btn = QPushButton("수정")
        self.edit_btn.setEnabled(False)
        self.edit_btn.clicked.connect(self._handle_edit_set)
        
        input_layout.addWidget(self.name_input)
        input_layout.addWidget(self.add_btn)
        input_layout.addWidget(self.edit_btn)
        main_layout.addLayout(input_layout)

        # 3. 삭제 버튼
        self.delete_btn = QPushButton("삭제")
        self.delete_btn.setEnabled(False)
        self.delete_btn.clicked.connect(self._handle_delete_set)
        main_layout.addWidget(self.delete_btn)

        # 4. 닫기 버튼
        self.button_box = QDialogButtonBox(QDialogButtonBox.Close)
        self.button_box.rejected.connect(self.reject) # QDialogButtonBox.Close는 rejected 시그널 발생
        main_layout.addWidget(self.button_box)

    def _load_sets(self):
        """DB에서 세트 목록을 불러와 리스트 위젯에 표시합니다."""
        self.set_list_widget.clear()
        try:
            # '전체 단어'를 제외한 실제 세트만 로드
            all_sets = self.controller.get_all_sets()
            self.sets = [s for s in all_sets if s['set_id'] is not None]
            
            for s in self.sets:
                item = QListWidgetItem(f"{s['set_name']} (단어 수: {s['total_words']})")
                item.setData(Qt.UserRole, s['set_id']) # set_id를 사용자 데이터로 저장
                self.set_list_widget.addItem(item)
                
        except Exception as e:
            QMessageBox.critical(self, "오류", f"세트 목록 로드 실패: {e}")

    def _toggle_edit_delete_buttons(self):
        """선택 상태에 따라 수정/삭제 버튼 활성화/비활성화"""
        is_selected = self.set_list_widget.currentItem() is not None
        self.edit_btn.setEnabled(is_selected)
        self.delete_btn.setEnabled(is_selected)
        if is_selected:
            # 선택된 세트 이름을 입력창에 미리 표시
            current_item = self.set_list_widget.currentItem()
            set_name = current_item.text().split(' (단어 수:')[0]
            self.name_input.setText(set_name)
        else:
            self.name_input.clear()

    # --- 이벤트 핸들러 ---
    
    def _handle_add_set(self):
        """세트 추가 처리"""
        set_name = self.name_input.text().strip()
        if not set_name:
            QMessageBox.warning(self, "경고", "세트 이름을 입력해 주세요.")
            return

        try:
            self.controller.add_set(set_name)
            self._load_sets()
            self.name_input.clear()
            QMessageBox.information(self, "성공", f"세트 '{set_name}'가 추가되었습니다.")
            self.set_data_changed.emit()
        except ValidationError as e:
            QMessageBox.warning(self, "경고", str(e))
        except DatabaseError as e:
            QMessageBox.warning(self, "오류", str(e))
        except Exception as e:
            QMessageBox.critical(self, "심각한 오류", f"세트 추가 중 오류 발생: {e}")

    def _handle_edit_set(self):
        """세트 수정 처리"""
        current_item = self.set_list_widget.currentItem()
        if not current_item:
            return

        set_id = current_item.data(Qt.UserRole)
        new_name = self.name_input.text().strip()
        
        if not new_name:
            QMessageBox.warning(self, "경고", "새 세트 이름을 입력해 주세요.")
            return
            
        old_name = current_item.text().split(' (단어 수:')[0]
        if old_name == new_name:
            QMessageBox.information(self, "정보", "이름이 변경되지 않았습니다.")
            return

        try:
            self.controller.update_set(set_id, new_name)
            self._load_sets()
            self.name_input.clear()
            QMessageBox.information(self, "성공", f"세트 이름이 '{new_name}'으로 수정되었습니다.")
            self.set_data_changed.emit()
        except ValidationError as e:
            QMessageBox.warning(self, "경고", str(e))
        except DatabaseError as e:
            QMessageBox.warning(self, "오류", str(e))
        except Exception as e:
            QMessageBox.critical(self, "심각한 오류", f"세트 수정 중 오류 발생: {e}")

    def _handle_delete_set(self):
        """세트 삭제 처리"""
        current_item = self.set_list_widget.currentItem()
        if not current_item:
            return

        set_id = current_item.data(Qt.UserRole)
        set_name = current_item.text().split(' (단어 수:')[0]

        reply = QMessageBox.question(self, '삭제 확인',
            f"세트 '{set_name}'를 삭제하시겠습니까? \n"
            f"이 세트에 속한 단어들은 '미지정'으로 처리됩니다 (단어 자체는 삭제되지 않음).",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            try:
                self.controller.delete_set(set_id)
                self._load_sets()
                QMessageBox.information(self, "성공", f"세트 '{set_name}'가 삭제되었습니다.")
                self.set_data_changed.emit()
            except DatabaseError as e:
                QMessageBox.warning(self, "오류", str(e))
            except Exception as e:
                QMessageBox.critical(self, "심각한 오류", f"세트 삭제 중 오류 발생: {e}")