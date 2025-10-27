# utils/exceptions.py

class VocabularyAppError(Exception):
    """애플리케이션의 기본 예외 클래스"""
    def __init__(self, message, original_exception=None):
        self.message = message
        self.original_exception = original_exception
        super().__init__(message)

class InitializationError(VocabularyAppError):
    """DB, 로깅 등 초기화 과정에서 발생하는 오류"""
    pass

class DatabaseError(VocabularyAppError):
    """DB 접근(Repository)에서 발생하는 오류"""
    pass

class ValidationError(VocabularyAppError):
    """데이터 유효성 검사(Controller)에서 발생하는 오류"""
    pass