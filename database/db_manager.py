# database/db_manager.py

import sqlite3
import os
from contextlib import contextmanager
from config.constants import DB_DIR, DB_NAME, DB_PRAGMAS
from config.logger_config import app_logger
from utils.exceptions import InitializationError, DatabaseError

class DBManager:
    """SQLite 데이터베이스 연결 및 관리를 위한 싱글톤 클래스"""

    _instance = None
    _conn = None

    def __new__(cls, *args, **kwargs):
        """싱글톤 패턴 구현"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize_db()
        return cls._instance

    def _initialize_db(self):
        """DB 연결 및 초기화 (테이블 생성)"""
        if DBManager._conn is not None:
            return

        # DB 디렉토리 생성
        if not os.path.exists(DB_DIR):
            os.makedirs(DB_DIR)

        db_path = os.path.join(DB_DIR, DB_NAME)

        try:
            # Row Factory를 사용하여 쿼리 결과를 딕셔너리처럼 접근할 수 있게 설정
            conn = sqlite3.connect(db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            DBManager._conn = conn
            
            self._apply_pragmas()
            self._create_tables()

            app_logger.info(f"데이터베이스 연결 및 초기화 성공: {db_path}")

        except sqlite3.Error as e:
            app_logger.critical(f"데이터베이스 연결 오류: {e}")
            raise InitializationError(f"데이터베이스 연결 중 오류 발생: {e}")
        except Exception as e:
            app_logger.critical(f"DB 초기화 중 예기치 않은 오류: {e}")
            raise InitializationError(f"DB 초기화 중 예기치 않은 오류 발생: {e}")

    def _apply_pragmas(self):
        """DB 성능 및 무결성을 위한 PRAGMA 설정 적용"""
        cursor = DBManager._conn.cursor()
        for pragma, value in DB_PRAGMAS.items():
            try:
                cursor.execute(f"PRAGMA {pragma} = {value};")
            except sqlite3.Error as e:
                app_logger.warning(f"PRAGMA {pragma} 설정 실패: {e}")
        DBManager._conn.commit()

    def _create_tables(self):
        """schema.sql 파일을 읽어 테이블 생성 쿼리를 실행"""
        schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
        
        if not os.path.exists(schema_path):
            app_logger.error(f"스키마 파일 없음: {schema_path}")
            raise InitializationError("데이터베이스 스키마 파일(schema.sql)을 찾을 수 없습니다.")

        with open(schema_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()

        try:
            DBManager._conn.executescript(sql_script)
            DBManager._conn.commit()
            app_logger.info("데이터베이스 테이블 생성 완료")
        except sqlite3.Error as e:
            app_logger.critical(f"테이블 생성 오류: {e}")
            raise InitializationError(f"데이터베이스 테이블 생성 중 오류 발생: {e}")

    def get_connection(self) -> sqlite3.Connection:
        """현재 DB 연결 객체를 반환합니다."""
        if DBManager._conn is None:
            raise DatabaseError("DB 연결이 초기화되지 않았습니다.")
        return DBManager._conn

    def close_connection(self):
        """DB 연결을 닫습니다."""
        if DBManager._conn:
            DBManager._conn.close()
            DBManager._conn = None
            DBManager._instance = None
            app_logger.info("데이터베이스 연결 종료")

@contextmanager
def transaction():
    """
    DB 트랜잭션을 위한 컨텍스트 매니저. 
    블록 진입 시 커넥션을 제공하고, 정상 종료 시 커밋, 예외 발생 시 롤백합니다.
    """
    conn = DBManager().get_connection()
    try:
        yield conn
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        app_logger.error(f"DB 트랜잭션 오류 발생: {e}", exc_info=True)
        raise DatabaseError(f"데이터베이스 작업 실패: {e}")
    except Exception as e:
        conn.rollback()
        app_logger.error(f"트랜잭션 중 예기치 않은 오류: {e}", exc_info=True)
        raise DatabaseError("알 수 없는 DB 트랜잭션 오류 발생")