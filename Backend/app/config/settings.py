"""
应用配置模块
支持多环境：development / testing / production
"""

import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """基础配置（可被子类覆盖）"""

    SECRET_KEY = os.environ.get("SECRET_KEY", "atelier-indigo-dev-key-change-in-prod")

    # -------------------- 数据库 --------------------
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # -------------------- 日志 --------------------
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")

    # -------------------- API --------------------
    API_TITLE = "蓝染衣橱 · API"
    API_VERSION = "v1"

    # -------------------- 分页默认值 --------------------
    DEFAULT_PAGE = 1
    DEFAULT_PER_PAGE = 20
    MAX_PER_PAGE = 100

    # -------------------- 商品分类（可扩展） --------------------
    CATEGORIES = [
        "裙子",
        "裤子",
        "上衣",
        "外套",
        "内衣",
        "帽子",
        "饰品",
        "鞋",
        "包",
        "套装",
        "其他",
    ]


class DevelopmentConfig(Config):
    """开发环境配置"""

    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(basedir, 'dev.db')}"
    )


class TestingConfig(Config):
    """测试环境配置"""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(Config):
    """生产环境配置（微信云托管 / 通用 Linux 容器）"""

    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"mysql+pymysql://root@127.0.0.1:3306/atelier?charset=utf8mb4",
    )


# 环境映射
config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
