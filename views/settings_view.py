# views/settings_view.py

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, 
                             QLabel, QPushButton, QFileDialog, QMessageBox,
                             QTabWidget, QFrame, QCheckBox, QSpinBox, QComboBox)
from PyQt5.QtCore import Qt, pyqtSignal
from config.logger_config import app_logger
from controllers.settings_controller import SettingsController
import os

class SettingsView(QWidget):
    """'설정' 탭의 UI와 설정 관리 및 데이터 관리 기능을 담당합니다."""
    
    # 설정이 변경되었을 때 메인 윈도우에 알리는 시그널 (테마/폰트 등)
    settings_updated = pyqtSignal()
    # 데이터가 변경되었을 때 (초기화/복원/CSV) 대시보드 업데이트를 위한 시그널
    data_changed = pyqtSignal() 

    def __init__(self):
        super().__init__()
        self.controller = SettingsController()
        
        self._setup_ui()
        self._load_initial_settings()
        
    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignTop)
        
        main_layout.addWidget(QLabel("<h1 style='color: #4682B4;'>⚙️ 프로그램 설정</h1>"))
        
        # 탭 위젯 (UI/UX 설정, 데이터 관리)
        self.tab_widget = QTabWidget()
        
        # 1. UI/UX 설정 탭
        self.ui_settings_tab = QWidget()
        self._setup_ui_settings_tab()
        self.tab_widget.addTab(self.ui_settings_tab, "🎨 UI/UX 설정")
        
        # 2. 데이터 관리 탭
        self.data_management_tab = QWidget()
        self._setup_data_management_tab()
        self.tab_widget.addTab(self.data_management_tab, "💾 데이터 관리")
        
        main_layout.addWidget(self.tab_widget)
        main_layout.addStretch(1)

    def _setup_ui_settings_tab(self):
        layout = QGridLayout(self.ui_settings_tab)
        layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        
        row = 0
        
        # 1. 자동 발음 설정 (TTS)
        layout.addWidget(QLabel("단어 자동 발음 (TTS):"), row, 0)
        self.tts_checkbox = QCheckBox("플래시카드 표시 시 자동 발음")
        self.tts_checkbox.stateChanged.connect(
            lambda state: self._save_setting('auto_play_sound', '1' if state == Qt.Checked else '0')
        )
        layout.addWidget(self.tts_checkbox, row, 1)
        row += 1
        
        # 2. 테마 설정
        layout.addWidget(QLabel("테마 모드:"), row, 0)
        self.theme_combo = QComboBox()
        self.theme_combo.addItem("라이트 모드", "light")
        self.theme_combo.addItem("다크 모드 (미구현)", "dark") # 6단계에서는 로직만 구현
        self.theme_combo.currentTextChanged.connect(
            lambda text: self._save_setting('theme_mode', self.theme_combo.currentData())
        )
        layout.addWidget(self.theme_combo, row, 1)
        row += 1
        
        # 3. 폰트 크기 설정
        layout.addWidget(QLabel("기본 폰트 크기:"), row, 0)
        self.font_spinner = QSpinBox()
        self.font_spinner.setRange(10, 20)
        self.font_spinner.setSuffix("pt")
        self.font_spinner.valueChanged.connect(
            lambda value: self._save_setting('font_size', str(value))
        )
        layout.addWidget(self.font_spinner, row, 1)
        row += 1
        
        layout.setRowStretch(row, 1) # 남은 공간 채우기

    def _setup_data_management_tab(self):
        layout = QVBoxLayout(self.data_management_tab)
        layout.setAlignment(Qt.AlignTop)

        # 1. CSV 가져오기/내보내기 그룹
        csv_group = QFrame()
        csv_group.setFrameShape(QFrame.StyledPanel)
        csv_layout = QGridLayout(csv_group)
        csv_layout.addWidget(QLabel("<h2>CSV 데이터 관리</h2>"), 0, 0, 1, 2)
        
        self.import_btn = QPushButton("📥 CSV에서 단어 가져오기")
        self.import_btn.clicked.connect(self._handle_import_csv)
        csv_layout.addWidget(self.import_btn, 1, 0)
        
        self.export_btn = QPushButton("📤 단어 전체 CSV로 내보내기")
        self.export_btn.clicked.connect(self._handle_export_csv)
        csv_layout.addWidget(self.export_btn, 1, 1)
        
        layout.addWidget(csv_group)

        # 2. DB 백업/복원 그룹
        db_group = QFrame()
        db_group.setFrameShape(QFrame.StyledPanel)
        db_layout = QGridLayout(db_group)
        db_layout.addWidget(QLabel("<h2>데이터베이스 백업 및 복원</h2>"), 0, 0, 1, 2)
        
        self.backup_btn = QPushButton("💾 DB 백업")
        self.backup_btn.clicked.connect(self._handle_backup_db)
        db_layout.addWidget(self.backup_btn, 1, 0)
        
        self.restore_btn = QPushButton("🔄 DB 복원")
        self.restore_btn.clicked.connect(self._handle_restore_db)
        db_layout.addWidget(self.restore_btn, 1, 1)
        
        layout.addWidget(db_group)
        
        # 3. 데이터 초기화
        reset_group = QFrame()
        reset_group.setFrameShape(QFrame.StyledPanel)
        reset_layout = QVBoxLayout(reset_group)
        reset_layout.addWidget(QLabel("<h2>모든 데이터 초기화</h2>"))
        reset_label = QLabel("경고: 이 작업은 모든 단어, 세트, 학습 기록을 영구적으로 삭제합니다.")
        reset_label.setStyleSheet("color: red;")
        reset_layout.addWidget(reset_label)
        
        self.reset_btn = QPushButton("💣 모든 단어 및 학습 기록 초기화")
        self.reset_btn.setStyleSheet("background-color: #CD5C5C; color: white; padding: 10px;")
        self.reset_btn.clicked.connect(self._handle_reset_data)
        reset_layout.addWidget(self.reset_btn)

        layout.addWidget(reset_group)
        layout.addStretch(1)

    # --- 설정 로직 ---

    def _load_initial_settings(self):
        """DB에서 초기 설정 값을 로드하여 UI에 반영합니다."""
        settings = self.controller.get_all_settings()
        
        # 1. TTS 체크박스
        tts_val = settings.get('auto_play_sound', '0')
        self.tts_checkbox.setChecked(tts_val == '1')
        
        # 2. 테마 콤보박스
        theme_val = settings.get('theme_mode', 'light')
        index = self.theme_combo.findData(theme_val)
        if index != -1:
            self.theme_combo.setCurrentIndex(index)
            
        # 3. 폰트 크기
        try:
            font_size = int(settings.get('font_size', '14'))
            self.font_spinner.setValue(font_size)
        except ValueError:
            self.font_spinner.setValue(14)
            
    def _save_setting(self, key: str, value: str):
        """UI 변경 시 DB에 설정 값을 저장합니다."""
        try:
            self.controller.update_setting(key, value)
            QMessageBox.information(self, "설정 저장", f"'{key}' 설정이 저장되었습니다.")
            self.settings_updated.emit()
        except Exception as e:
            QMessageBox.critical(self, "오류", f"설정 저장 중 오류 발생: {e}")

    # --- 데이터 관리 로직 ---

    def _handle_import_csv(self):
        """CSV 파일을 선택하여 단어를 가져옵니다."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "CSV 파일 선택", "", "CSV 파일 (*.csv);;모든 파일 (*)"
        )
        if file_path:
            try:
                count = self.controller.import_words_from_csv(file_path)
                QMessageBox.information(self, "가져오기 성공", f"{count}개의 새 단어를 단어장에 추가했습니다.")
                self.data_changed.emit() # 데이터 변경 시그널
            except Exception as e:
                QMessageBox.critical(self, "오류", f"CSV 가져오기 실패: {e}")

    def _handle_export_csv(self):
        """단어 목록을 CSV 파일로 내보냅니다."""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "CSV 파일 저장", "my_vocabulary.csv", "CSV 파일 (*.csv)"
        )
        if file_path:
            try:
                self.controller.export_words_to_csv(file_path)
                QMessageBox.information(self, "내보내기 성공", f"단어 목록을 다음 파일에 저장했습니다.\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "오류", f"CSV 내보내기 실패: {e}")

    def _handle_backup_db(self):
        """데이터베이스를 백업합니다."""
        dir_path = QFileDialog.getExistingDirectory(self, "백업 저장 폴더 선택")
        if dir_path:
            try:
                backup_path = self.controller.backup_database(dir_path)
                QMessageBox.information(self, "백업 성공", f"데이터베이스 백업 성공:\n{backup_path}")
            except Exception as e:
                QMessageBox.critical(self, "오류", f"DB 백업 실패: {e}")
                
    def _handle_restore_db(self):
        """데이터베이스를 복원합니다."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "복원할 DB 파일 선택", "", "DB 파일 (*.db);;모든 파일 (*)"
        )
        if file_path:
            reply = QMessageBox.question(
                self, 'DB 복원 확인', 
                "**경고**: 현재 데이터는 복원하는 파일로 덮어씌워집니다. 계속하시겠습니까?", 
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                try:
                    self.controller.restore_database(file_path)
                    QMessageBox.warning(self, "복원 완료", "데이터베이스 복원이 완료되었습니다.\n**변경 사항을 적용하려면 프로그램을 재시작해야 합니다.**")
                    self.data_changed.emit()
                except Exception as e:
                    QMessageBox.critical(self, "오류", f"DB 복원 실패: {e}")
                
    def _handle_reset_data(self):
        """모든 단어 및 학습 기록을 초기화합니다."""
        reply = QMessageBox.question(
            self, '데이터 초기화 확인', 
            "**최종 경고**: 모든 단어와 학습 기록이 영구적으로 삭제됩니다. 계속하시겠습니까?", 
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.controller.reset_all_data()
                QMessageBox.information(self, "초기화 완료", "모든 단어 및 학습 기록이 삭제되었습니다.")
                self.data_changed.emit()
                # UI 설정도 초기값으로 로드
                self._load_initial_settings()
            except Exception as e:
                QMessageBox.critical(self, "오류", f"데이터 초기화 실패: {e}")