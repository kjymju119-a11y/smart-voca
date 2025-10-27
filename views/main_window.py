# views/main_window.py (업데이트)

# ... (기존 임포트 유지) ...
from PyQt5.QtWidgets import (
    QMainWindow, # ⬅️ QMainWindow를 임포트 리스트에 추가합니다.
    QApplication, 
    QWidget, 
    QVBoxLayout, 
    QHBoxLayout, 
    QTabWidget
)
from views.word_management_view import WordManagementView
from views.dashboard_view import DashboardView
from views.learning_view import LearningView 
from views.test_view import TestView 

class MainWindow(QMainWindow):
    # ... (__init__ 유지) ...
        
    def _setup_ui(self):
        # ... (기존 self.central_widget, self.main_layout, self.tab_widget 설정 유지) ...

        # 1. 대시보드 탭 (기존 코드 유지)
        self.dashboard_view = DashboardView(self.word_controller) 
        self.tab_widget.addTab(self.dashboard_view, "📊 대시보드")
        
        # 2. 단어 관리 탭 (기존 코드 유지)
        self.word_management_view = WordManagementView(self.word_controller)
        self.tab_widget.addTab(self.word_management_view, "📚 단어 관리")
        
        # 3. 학습하기 탭
        self.learning_view = LearningView(self.word_controller, self.learning_controller) 
        self.tab_widget.addTab(self.learning_view, "📝 학습하기")
        
        # 4. 시험보기 탭
        self.test_view = TestView(self.word_controller)
        self.tab_widget.addTab(self.test_view, "💯 시험보기")

        # ... (나머지 탭 추가 유지) ...

        # 초기 탭을 대시보드로 설정
        self.tab_widget.setCurrentIndex(0)
        
    def _connect_signals(self):
        """뷰 간의 데이터 변경 시그널을 연결합니다."""
        # 단어 관리 뷰에서 데이터가 변경되면 (추가/삭제/수정/세트 변경), 대시보드 업데이트
        self.word_management_view.data_changed.connect(self.dashboard_view.update_stats)
        
        # 학습 뷰에서 학습 기록이 저장되면 대시보드 업데이트
        self.learning_view.data_changed.connect(self.dashboard_view.update_stats) # ⬅️ 추가
        
        # 시험 뷰에서 시험 기록이 저장되면 대시보드 업데이트
        self.test_view.data_changed.connect(self.dashboard_view.update_stats) # ⬅️ 추가
        
        # 탭이 전환될 때마다 해당 뷰를 업데이트합니다.
        self.tab_widget.currentChanged.connect(self._handle_tab_change)
        
        # 초기 로드 시 대시보드 업데이트
        self.dashboard_view.update_stats()


    def _handle_tab_change(self, index):
        """탭 전환 시 해당 뷰의 데이터를 새로고침합니다."""
        current_widget = self.tab_widget.widget(index)
        
        if isinstance(current_widget, DashboardView):
            self.dashboard_view.update_stats()
        elif isinstance(current_widget, WordManagementView):
            self.word_management_view._load_data()
        # 학습 뷰나 시험 뷰로 이동 시, UI 초기화 또는 설정 갱신 로직 필요 (선택 사항)
        # elif isinstance(current_widget, LearningView):
        #     current_widget._load_sets()
        # elif isinstance(current_widget, TestView):
        #     current_widget._load_sets()