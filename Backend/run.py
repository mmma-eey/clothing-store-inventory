#!/usr/bin/env python
"""
蓝染衣橱 · 后端入口

启动方式:
    python run.py
    flask --app app run --debug
    FLASK_ENV=production python run.py
"""

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=app.config.get("DEBUG", False))
