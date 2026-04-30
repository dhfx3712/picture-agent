#!/usr/bin/env python3
# 生产环境WSGI入口，使用gunicorn运行
from app import app

if __name__ == "__main__":
    app.run()
