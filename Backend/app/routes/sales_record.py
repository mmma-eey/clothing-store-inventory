"""
销售记录 API 路由
"""

from flask import Blueprint, request
from app.services.sales_record_service import SalesRecordService
from app.utils import success, created, no_content

sales_bp = Blueprint("sales", __name__)


# ======================== CRUD ========================

@sales_bp.route("/", methods=["GET"])
def list_sales():
    """
    获取销售记录列表（分页）
    ---
    tags:
      - 销售管理
    parameters:
      - name: page
        in: query
        type: integer
        required: false
        default: 1
      - name: per_page
        in: query
        type: integer
        required: false
        default: 20
    responses:
      200:
        description: 销售记录列表
    """
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    items, meta = SalesRecordService.list_sales(page, per_page)
    return success(data=[i.to_dict() for i in items], meta=meta.to_dict())


@sales_bp.route("/search", methods=["GET"])
def search_sales():
    """
    搜索销售记录
    ---
    tags:
      - 销售管理
    parameters:
      - name: product_id
        in: query
        type: integer
        required: false
      - name: payment_method
        in: query
        type: string
        required: false
      - name: sale_date_start
        in: query
        type: string
        required: false
      - name: sale_date_end
        in: query
        type: string
        required: false
      - name: amount_min
        in: query
        type: number
        required: false
      - name: amount_max
        in: query
        type: number
        required: false
      - name: page
        in: query
        type: integer
        required: false
        default: 1
      - name: per_page
        in: query
        type: integer
        required: false
        default: 20
    responses:
      200:
        description: 搜索结果
    """
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)

    items, meta = SalesRecordService.search_sales(
        product_id=request.args.get("product_id", type=int),
        payment_method=request.args.get("payment_method"),
        sale_date_start=request.args.get("sale_date_start"),
        sale_date_end=request.args.get("sale_date_end"),
        amount_min=request.args.get("amount_min", type=float),
        amount_max=request.args.get("amount_max", type=float),
        page=page,
        per_page=per_page,
    )
    return success(data=[i.to_dict() for i in items], meta=meta.to_dict())


@sales_bp.route("/<int:record_id>", methods=["GET"])
def get_sales(record_id: int):
    """
    获取单条销售记录
    ---
    tags:
      - 销售管理
    parameters:
      - name: record_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: 销售记录详情
      404:
        description: 记录不存在
    """
    item = SalesRecordService.get_sales(record_id)
    return success(data=item.to_dict())


@sales_bp.route("/", methods=["POST"])
def create_sales():
    """
    新增销售记录
    ---
    tags:
      - 销售管理
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required: [sale_date, product_id, amount, profit, payment_method]
          properties:
            sale_date:
              type: string
              description: 销售日期 (YYYY-MM-DD)
            product_id:
              type: integer
              description: 关联商品ID
            amount:
              type: number
              description: 销售金额
            discount:
              type: number
              description: 优惠金额
            profit:
              type: number
              description: 利润
            payment_method:
              type: string
              description: 支付方式
            order_number:
              type: string
              description: 订单号
            note:
              type: string
              description: 备注
    responses:
      201:
        description: 创建成功
    """
    data = request.get_json(force=True, silent=True) or {}
    item = SalesRecordService.create_sales(data)
    return created(data=item.to_dict())


@sales_bp.route("/<int:record_id>", methods=["PUT"])
def update_sales(record_id: int):
    """
    更新销售记录（全量）
    ---
    tags:
      - 销售管理
    parameters:
      - name: record_id
        in: path
        type: integer
        required: true
      - name: body
        in: body
        required: true
        schema:
          type: object
    responses:
      200:
        description: 更新成功
    """
    data = request.get_json(force=True, silent=True) or {}
    item = SalesRecordService.update_sales(record_id, data)
    return success(data=item.to_dict(), message="更新成功")


@sales_bp.route("/<int:record_id>", methods=["DELETE"])
def delete_sales(record_id: int):
    """
    删除销售记录
    ---
    tags:
      - 销售管理
    parameters:
      - name: record_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: 删除成功
    """
    SalesRecordService.delete_sales(record_id)
    return no_content(message="删除成功")
