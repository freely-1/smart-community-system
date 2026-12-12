"""统一异常定义 - 单元二新增"""
class CommunitySystemError(Exception):
    """系统基础异常类"""
    pass

class ValidationError(CommunitySystemError):
    """数据验证异常"""
    pass

class BusinessLogicError(CommunitySystemError):
    """业务逻辑异常"""
    pass

class DatabaseError(CommunitySystemError):
    """数据库操作异常"""
    pass

class NotFoundError(DatabaseError):
    """数据未找到异常"""
    pass

class DuplicateError(DatabaseError):
    """数据重复异常"""
    pass