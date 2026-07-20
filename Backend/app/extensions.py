"""
Flask 扩展初始化
所有扩展在此创建（不绑定 app），由应用工厂在 create_app 中 init_app
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS

db = SQLAlchemy()
migrate = Migrate()
cors = CORS()
