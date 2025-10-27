# utils/date_helper.py

from datetime import datetime

def get_current_timestamp(format_string="%Y-%m-%d %H:%M:%S"):
    """
    현재 지역 시간(Local time)을 지정된 형식의 문자열로 반환합니다.
    SQLite datetime('now', 'localtime')과 일치하는 형식입니다.
    """
    return datetime.now().strftime(format_string)