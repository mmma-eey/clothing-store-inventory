"""
统一 API 响应格式
"""

from typing import Any
from flask import jsonify


def success(data: Any = None, message: str = "ok", meta: dict = None) -> tuple:
    """成功响应"""
    body = {"code": 200, "message": message, "data": data}
    if meta:
        body["meta"] = meta
    return jsonify(body), 200


def created(data: Any = None, message: str = "创建成功") -> tuple:
    """201 响应"""
    return jsonify({"code": 201, "message": message, "data": data}), 201


def no_content(message: str = "删除成功") -> tuple:
    """204 响应"""
    return jsonify({"code": 204, "message": message, "data": None}), 200


def fail(message: str = "请求失败", status_code: int = 400, data: Any = None) -> tuple:
    """失败响应"""
    return jsonify({"code": status_code, "message": message, "data": data}), status_code
