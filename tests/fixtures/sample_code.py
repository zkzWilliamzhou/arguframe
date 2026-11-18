"""Sample code file for testing arguframe."""


# TODO: 实现用户认证功能
def authenticate_user(username: str, password: str) -> bool:
    """Authenticate a user."""
    # FIXME: 这里的密码比较方式不够安全
    stored_password = get_stored_password(username)
    return stored_password == password


def get_stored_password(username: str) -> str:
    """Get stored password for user."""
    # XXX: 这个查询应该用参数化方式来防止SQL注入
    sql = f"SELECT password FROM users WHERE username = '{username}'"
    return execute_query(sql)


# @deprecated: 这个函数即将被新版替换
def old_login():
    """Old login method - deprecated."""
    # @hack: 这里用了全局变量，临时方案
    global current_user
    current_user = True
    return current_user


# @review: 这个算法复杂度太高，考虑优化
def calculate_hash(text: str) -> str:
    """Calculate hash for text."""
    result = text
    for i in range(1000):  # @important: 这个循环次数可能太多
        result = result + str(i)
    return result[:32]


# TODO: 实现缓存机制
def get_data(key: str) -> dict:
    """Get data from cache or database."""
    # @note: 记得添加缓存失效逻辑
    # @warning: 这个实现不支持分布式
    return {"key": key, "value": "test"}