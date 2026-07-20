"""
Flask 应用工厂
"""

import os
import logging
from flask import Flask

from app.config.settings import config_map
from app.extensions import db, migrate, cors


def register_error_handlers(app: Flask):
    """注册全局错误处理器"""

    from app.utils.errors import AppError, NotFoundError, ValidationError, ConflictError

    @app.errorhandler(AppError)
    def handle_app_error(e: AppError):
        from app.utils.response import fail

        return fail(message=e.message, status_code=e.status_code, data=e.payload)

    @app.errorhandler(404)
    def handle_404(_e):
        from app.utils.response import fail

        return fail(message="接口不存在", status_code=404)

    @app.errorhandler(405)
    def handle_405(_e):
        from app.utils.response import fail

        return fail(message="请求方法不允许", status_code=405)

    @app.errorhandler(500)
    def handle_500(e):
        app.logger.error(f"Server Error: {e}", exc_info=True)
        from app.utils.response import fail

        return fail(message="服务器内部错误", status_code=500)


def register_blueprints(app: Flask):
    """注册所有蓝图"""
    from app.routes.inventory import inventory_bp
    from app.routes.sales_record import sales_bp
    from app.routes.upload import upload_bp

    app.register_blueprint(inventory_bp, url_prefix="/api/v1/inventory")
    app.register_blueprint(sales_bp, url_prefix="/api/v1/sales")
    app.register_blueprint(upload_bp, url_prefix="/api/v1/upload")


def configure_logging(app: Flask):
    """配置日志"""
    if not app.debug and not app.testing:
        if not os.path.exists("logs"):
            os.mkdir("logs")
        file_handler = logging.FileHandler("logs/app.log", encoding="utf-8")
        file_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
            )
        )
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.DEBUG if app.debug else logging.INFO)
    app.logger.info("蓝染衣橱后端服务启动")

    import sys
    app.logger.info(f"Python: {sys.version}")


def build_openapi_spec(app: Flask) -> dict:
    """手工构建 OpenAPI 3.0 规范 JSON"""
    spec = {
        "openapi": "3.0.3",
        "info": {
            "title": "蓝染衣橱 · API",
            "version": "v1",
            "description": "服装店库存管理与销售记账后端接口文档。\n\n所有接口统一返回格式：\n```json\n{\"code\": 200, \"message\": \"ok\", \"data\": ...}\n```",
        },
        "servers": [{"url": "http://localhost:5000", "description": "开发服务器"}],
        "tags": [
            {"name": "库存管理", "description": "商品入库、查询、编辑、删除与搜索"},
            {"name": "销售管理", "description": "销售记录增删改查与搜索"},
            {"name": "文件上传", "description": "图片上传到 COS 对象存储"},
        ],
        "paths": {
            "/api/v1/inventory/": {
                "get": {
                    "tags": ["库存管理"],
                    "summary": "获取库存列表（分页）",
                    "parameters": [
                        {"name": "page", "in": "query", "schema": {"type": "integer", "default": 1}},
                        {"name": "per_page", "in": "query", "schema": {"type": "integer", "default": 20}},
                    ],
                    "responses": {"200": {"description": "成功"}},
                },
                "post": {
                    "tags": ["库存管理"],
                    "summary": "新增商品入库",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["name", "order_number", "category", "supplier", "size", "size_quantity", "purchase_price"],
                                    "properties": {
                                        "name": {"type": "string", "description": "商品名称"},
                                        "image_url": {"type": "string", "description": "图片URL"},
                                        "order_number": {"type": "string", "description": "单号（唯一）"},
                                        "category": {"type": "string", "description": "商品分类 (裙子/裤子/上衣/外套/鞋/包/饰品/帽子/内衣/套装/其他)"},
                                        "sub_category": {"type": "string", "description": "子分类（可选）"},
                                        "supplier": {"type": "string", "description": "商家来源"},
                                        "size": {"type": "string", "description": "尺码，逗号分隔如 S,M,L"},
                                        "size_quantity": {"type": "object", "description": "各尺码数量如 {\\\"S\\\":10,\\\"M\\\":15}"},
                                        "purchase_price": {"type": "number", "description": "进价"},
                                    },
                                }
                            }
                        },
                    },
                    "responses": {"201": {"description": "创建成功"}, "409": {"description": "单号冲突"}},
                },
            },
            "/api/v1/inventory/search": {
                "get": {
                    "tags": ["库存管理"],
                    "summary": "高级搜索 — 关键字模糊 / 标签分类 / 价格区间 / 入库时间区间",
                    "parameters": [
                        {"name": "keyword", "in": "query", "schema": {"type": "string"}, "description": "模糊匹配名称、商家、单号"},
                        {"name": "category", "in": "query", "schema": {"type": "string"}, "description": "分类精确匹配"},
                        {"name": "sub_category", "in": "query", "schema": {"type": "string"}, "description": "子分类精确匹配"},
                        {"name": "supplier", "in": "query", "schema": {"type": "string"}, "description": "商家精确匹配"},
                        {"name": "price_min", "in": "query", "schema": {"type": "number"}, "description": "最低进价"},
                        {"name": "price_max", "in": "query", "schema": {"type": "number"}, "description": "最高进价"},
                        {"name": "stock_in_start", "in": "query", "schema": {"type": "string"}, "description": "入库起始时间 (ISO8601)"},
                        {"name": "stock_in_end", "in": "query", "schema": {"type": "string"}, "description": "入库截止时间 (ISO8601)"},
                        {"name": "page", "in": "query", "schema": {"type": "integer", "default": 1}},
                        {"name": "per_page", "in": "query", "schema": {"type": "integer", "default": 20}},
                    ],
                    "responses": {"200": {"description": "搜索结果"}},
                }
            },
            "/api/v1/inventory/{item_id}": {
                "get": {
                    "tags": ["库存管理"],
                    "summary": "获取单个商品详情",
                    "parameters": [{"name": "item_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"200": {"description": "成功"}, "404": {"description": "不存在"}},
                },
                "put": {
                    "tags": ["库存管理"],
                    "summary": "全量更新商品",
                    "parameters": [{"name": "item_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"200": {"description": "成功"}},
                },
                "patch": {
                    "tags": ["库存管理"],
                    "summary": "部分更新商品",
                    "parameters": [{"name": "item_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"200": {"description": "成功"}},
                },
                "delete": {
                    "tags": ["库存管理"],
                    "summary": "删除商品",
                    "parameters": [{"name": "item_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"200": {"description": "成功"}},
                },
            },
            "/api/v1/inventory/meta/categories": {
                "get": {"tags": ["库存管理"], "summary": "获取所有已存在的分类列表", "responses": {"200": {"description": "成功"}}}
            },
            "/api/v1/inventory/meta/suppliers": {
                "get": {"tags": ["库存管理"], "summary": "获取所有商家列表", "responses": {"200": {"description": "成功"}}}
            },
            "/api/v1/sales/": {
                "get": {
                    "tags": ["销售管理"],
                    "summary": "获取销售记录列表（分页）",
                    "parameters": [
                        {"name": "page", "in": "query", "schema": {"type": "integer", "default": 1}},
                        {"name": "per_page", "in": "query", "schema": {"type": "integer", "default": 20}},
                    ],
                    "responses": {"200": {"description": "成功"}},
                },
                "post": {
                    "tags": ["销售管理"],
                    "summary": "新增销售记录",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["sale_date", "product_id", "amount", "profit", "payment_method"],
                                    "properties": {
                                        "sale_date": {"type": "string", "description": "销售日期 YYYY-MM-DD"},
                                        "product_id": {"type": "integer", "description": "关联商品ID"},
                                        "amount": {"type": "number", "description": "销售金额"},
                                        "discount": {"type": "number", "description": "优惠金额"},
                                        "profit": {"type": "number", "description": "利润"},
                                        "payment_method": {"type": "string", "description": "支付方式"},
                                        "order_number": {"type": "string", "description": "订单号"},
                                        "note": {"type": "string", "description": "备注"},
                                    },
                                }
                            }
                        },
                    },
                    "responses": {"201": {"description": "创建成功"}},
                },
            },
            "/api/v1/sales/search": {
                "get": {
                    "tags": ["销售管理"],
                    "summary": "搜索销售记录",
                    "parameters": [
                        {"name": "product_id", "in": "query", "schema": {"type": "integer"}},
                        {"name": "payment_method", "in": "query", "schema": {"type": "string"}},
                        {"name": "sale_date_start", "in": "query", "schema": {"type": "string"}},
                        {"name": "sale_date_end", "in": "query", "schema": {"type": "string"}},
                        {"name": "amount_min", "in": "query", "schema": {"type": "number"}},
                        {"name": "amount_max", "in": "query", "schema": {"type": "number"}},
                        {"name": "page", "in": "query", "schema": {"type": "integer", "default": 1}},
                        {"name": "per_page", "in": "query", "schema": {"type": "integer", "default": 20}},
                    ],
                    "responses": {"200": {"description": "搜索结果"}},
                }
            },
            "/api/v1/sales/{record_id}": {
                "get": {
                    "tags": ["销售管理"],
                    "summary": "获取单条销售记录",
                    "parameters": [{"name": "record_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"200": {"description": "成功"}, "404": {"description": "不存在"}},
                },
                "put": {
                    "tags": ["销售管理"],
                    "summary": "更新销售记录",
                    "parameters": [{"name": "record_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"200": {"description": "成功"}},
                },
                "delete": {
                    "tags": ["销售管理"],
                    "summary": "删除销售记录",
                    "parameters": [{"name": "record_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                    "responses": {"200": {"description": "成功"}},
                },
            },
            "/api/health": {
                "get": {"tags": ["系统"], "summary": "健康检查", "responses": {"200": {"description": "ok"}}}
            },
            "/api/v1/upload/image": {
                "post": {
                    "tags": ["文件上传"],
                    "summary": "上传图片到 COS（multipart/form-data）",
                    "description": "接收图片文件，上传到腾讯云 COS 对象存储，返回公网访问 URL。支持 jpg/jpeg/png/gif/webp/bmp，最大 10MB。",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "multipart/form-data": {
                                "schema": {
                                    "type": "object",
                                    "required": ["file"],
                                    "properties": {
                                        "file": {"type": "string", "format": "binary", "description": "图片文件"},
                                    },
                                }
                            }
                        },
                    },
                    "responses": {
                        "200": {
                            "description": "上传成功",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "code": {"type": "integer", "example": 200},
                                            "message": {"type": "string", "example": "ok"},
                                            "data": {
                                                "type": "object",
                                                "properties": {
                                                    "url": {"type": "string", "description": "COS 公网访问 URL"},
                                                    "filename": {"type": "string", "description": "文件名"},
                                                },
                                            },
                                        },
                                    }
                                }
                            },
                        },
                        "422": {"description": "参数错误 / 文件格式不支持"},
                        "503": {"description": "COS 未配置"},
                    },
                }
            },
            "/api/v1/upload/image/base64": {
                "post": {
                    "tags": ["文件上传"],
                    "summary": "base64 方式上传图片",
                    "description": "接收 base64 编码的图片数据，上传到 COS。适用于小程序端等不方便 multipart 的场景。",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["image"],
                                    "properties": {
                                        "image": {"type": "string", "description": "base64 图片（可带 data:image/xxx;base64, 前缀）"},
                                        "filename": {"type": "string", "description": "文件名，默认 image.jpg"},
                                    },
                                }
                            }
                        },
                    },
                    "responses": {"200": {"description": "上传成功"}},
                }
            },
        },
    }
    return spec


SWAGGER_UI_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>蓝染衣橱 · API 文档</title>
  <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css" />
  <style>
    html { box-sizing: border-box; overflow-y: scroll; }
    *, *:before, *:after { box-sizing: inherit; }
    body { margin: 0; background: #f5f3ee; }
    .swagger-ui .topbar { background: #2e4a7a; }
    .swagger-ui .topbar .download-url-wrapper .select-label { display: flex; align-items: center; }
    .swagger-ui .info .title { color: #1a2744; font-family: 'Georgia', 'Times New Roman', serif; }
    .swagger-ui .scheme-container { box-shadow: none; }
  </style>
</head>
<body>
  <div id="swagger-ui"></div>
  <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js" crossorigin></script>
  <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-standalone-preset.js" crossorigin></script>
  <script>
    window.onload = function() {
      SwaggerUIBundle({
        url: "/openapi.json",
        dom_id: "#swagger-ui",
        presets: [SwaggerUIBundle.presets.apis, SwaggerUIStandalonePreset],
        layout: "StandaloneLayout",
        defaultModelsExpandDepth: -1,
        docExpansion: "list",
        filter: true,
      });
    };
  </script>
</body>
</html>"""


def create_app(config_name: str = None) -> Flask:
    """
    应用工厂：根据环境名（development / testing / production）创建 Flask 实例。
    """
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "default")

    app = Flask(__name__)
    app.config.from_object(config_map.get(config_name, config_map["default"]))

    # 初始化扩展
    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # OpenAPI 规范 + Swagger UI（不依赖 flasgger，使用 CDN）
    @app.route("/docs/")
    def swagger_ui():
        return SWAGGER_UI_HTML, 200, {"Content-Type": "text/html; charset=utf-8"}

    @app.route("/openapi.json")
    def openapi_spec():
        from flask import jsonify
        return jsonify(build_openapi_spec(app))

    # 注册路由与错误处理
    register_blueprints(app)
    register_error_handlers(app)

    # 日志
    configure_logging(app)

    # 用于测试的健康检查
    @app.route("/api/health")
    def health():
        return {"status": "ok"}, 200

    return app
