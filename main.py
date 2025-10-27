# main.py

import sys
from PyQt5.QtWidgets import QApplication, QMainWindow # QMainWindow 추가
from views.main_window import MainWindow 
from config.logger_config import setup_logging
from config.constants import APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT
from config.logger_config import app_logger
from database.db_manager import DBManager

# 로깅 설정 초기화
setup_logging()
app_logger.info(f"--- {APP_NAME} 애플리케이션 시작 ---")

def main():
    """애플리케이션의 진입점 역할을 수행합니다."""
    
    # 데이터베이스 파일 초기화 (테이블 생성 등)
    try:
        DBManager() # ⬅️ DBManager 인스턴스를 생성하여 DB 초기화(싱글톤)
        app_logger.info("데이터베이스 초기화 완료 (테이블 및 초기 데이터 확인)")
    except Exception as e:
        app_logger.critical(f"데이터베이스 초기화 실패: {e}")
        # DB 초기화 실패 시 프로그램 종료
        sys.exit(1)

    # 1. QApplication 인스턴스 생성 (필수)
    app = QApplication(sys.argv) 
    app_logger.info("QApplication 인스턴스 생성")

    # 2. 메인 윈도우 인스턴스 생성 및 표시
    try:
        main_window = MainWindow() 
        main_window.show() # 창 표시
        app_logger.info("메인 윈도우 표시 완료")
    except Exception as e:
        app_logger.critical(f"메인 윈도우 생성/표시 실패: {e}")
        sys.exit(1)


    # 3. 이벤트 루프 실행 (가장 중요)
    # 이 메서드가 호출되어야 GUI 창이 화면에 유지되고 사용자 입력을 처리할 수 있습니다.
    app_logger.info("PyQt 이벤트 루프 진입")
    sys.exit(app.exec_()) 

if __name__ == '__main__':
    main()