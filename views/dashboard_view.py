# views/dashboard_view.py (업데이트)

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, 
                             QLabel, QFrame, QMessageBox)
from PyQt5.QtCore import Qt
from config.logger_config import app_logger
from controllers.word_controller import WordController
from controllers.learning_controller import LearningController # ⬅️ 임포트 추가

class DashboardView(QWidget):
    """대시보드 탭의 UI와 통계 표시를 담당합니다."""
    
    def __init__(self, word_controller: WordController):
        super().__init__()
        self.word_controller = word_controller
        self.learning_controller = LearningController() # ⬅️ LearningController 인스턴스
        self._setup_ui()
        
    def _setup_ui(self):
        """대시보드 화면의 레이아웃을 설정합니다."""
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignTop)
        
        main_layout.addWidget(QLabel("<h1 style='color: #2E8B57;'>👋 학습 대시보드</h1>"))
        
        # 2. 통계 카드 영역
        stats_grid = QGridLayout()
        
        # 카드 1: 총 단어 수
        self.total_words_frame = self._create_stat_card("총 단어 수", "0 개", "#4682B4")
        stats_grid.addWidget(self.total_words_frame, 0, 0)
        
        # 카드 2: 오늘 복습 단어 수 (핵심)
        self.review_count_frame = self._create_stat_card("오늘 복습할 단어", "0 개", "#DAA520")
        stats_grid.addWidget(self.review_count_frame, 0, 1)

        # 카드 3: 숙련도 평균
        self.avg_mastery_frame = self._create_stat_card("평균 숙련도", "N/A", "#6A5ACD")
        stats_grid.addWidget(self.avg_mastery_frame, 1, 0)
        
        # 카드 4: 오늘 학습 정답률
        self.today_accuracy_frame = self._create_stat_card("오늘 학습 정답률", "N/A", "#CD5C5C")
        stats_grid.addWidget(self.today_accuracy_frame, 1, 1)

        main_layout.addLayout(stats_grid)
        main_layout.addStretch(1)

    def _create_stat_card(self, title: str, value: str, color: str):
        """통계 표시를 위한 카드 위젯을 생성합니다. (내부 라벨 반환을 위해 구조 변경)"""
        frame = QFrame()
        frame.setFrameShape(QFrame.StyledPanel)
        frame.setStyleSheet(f"background-color: {color}; color: white; border-radius: 10px; padding: 15px;")
        frame.setFixedHeight(120)
        
        layout = QVBoxLayout(frame)
        title_label = QLabel(f"<h3>{title}</h3>")
        title_label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        
        value_label = QLabel(f"<h1>{value}</h1>")
        value_label.setObjectName("value_label") # 값 업데이트를 위해 객체 이름 지정
        value_label.setAlignment(Qt.AlignBottom | Qt.AlignRight)
        
        layout.addWidget(title_label)
        layout.addStretch(1)
        layout.addWidget(value_label)
        
        return frame

    def _update_frame_value(self, frame: QFrame, value: str):
        """특정 프레임 내부의 value_label을 찾아 값을 업데이트합니다."""
        value_label = frame.findChild(QLabel, "value_label")
        if value_label:
            value_label.setText(f"<h1>{value}</h1>")

    def update_stats(self):
        """데이터를 로드하고 모든 통계 카드를 업데이트합니다."""
        app_logger.info("대시보드 통계 업데이트 시작")
        try:
            # 1. 단어 관련 통계 로드 (word_controller는 set_repo를 통해 total_words를 알 수 있음)
            word_sets = self.word_controller.get_all_sets()
            # '전체 단어' 세트의 total_words를 총 단어 수로 사용
            total_words = word_sets[0]['total_words'] if word_sets else 0
            
            # 2. 학습 관련 통계 로드
            stats = self.learning_controller.get_learning_stats()
            today_stats = stats['today']
            overall_stats = stats['overall']
            review_count = stats['review_count']
            
            # 3. UI 업데이트
            self._update_frame_value(self.total_words_frame, f"{total_words} 개")
            self._update_frame_value(self.review_count_frame, f"{review_count} 개")
            self._update_frame_value(self.avg_mastery_frame, f"{overall_stats['avg_mastery']:.1f} Lv")
            self._update_frame_value(self.today_accuracy_frame, f"{today_stats['accuracy']:.1f} %")
            
        except Exception as e:
            app_logger.error(f"대시보드 통계 업데이트 실패: {e}")
            QMessageBox.critical(self, "오류", f"대시보드 통계 로드 중 오류 발생: {e}")