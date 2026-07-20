"""
自定义异常类
"""


class AppError(Exception):
    """应用级异常基类"""

    def __init__(self, message: str, status_code: int = 400, payload: dict = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.payload = payload or {}


class NotFoundError(AppError):
    """资源未找到"""

    def __init__(self, message: str = "资源不存在"):
        super().__init__(message, status_code=404)


class ValidationError(AppError):
    """参数校验失败"""

    def __init__(self, message: str = "请求参数无效"):
        super().__init__(message, status_code=422)


class ConflictError(AppError):
    """资源冲突（如单号重复）"""

    def __init__(self, message: str = "资源冲突"):
        super().__init__(message, status_code=409)


class DatabaseError(AppError):
    """数据库操作异常"""

    def __init__(self, message: str = "数据库操作失败"):
        super().__init__(message, status_code=500)
