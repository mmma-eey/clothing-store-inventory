"""
库存 API 路由
"""

from flask import Blueprint, request, current_app
from app.services.inventory_service import InventoryService
from app.utils import success, created, no_content, fail
from app.utils.errors import AppError

inventory_bp = Blueprint("inventory", __name__)


# ======================== CRUD ========================

@inventory_bp.route("/", methods=["GET"])
def list_inventory():
    """
    获取库存列表（分页）
    ---
    tags:
      - 库存管理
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
        description: 商品列表
    """
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    items, meta = InventoryService.list_inventory(page, per_page)
    return success(data=[i.to_dict() for i in items], meta=meta.to_dict())


@inventory_bp.route("/search", methods=["GET"])
def search_inventory():
    """
    高级搜索：关键字模糊查询 + 标签精确查询 + 价格区间 + 时间区间
    ---
    tags:
      - 库存管理
    parameters:
      - name: keyword
        in: query
        type: string
        required: false
        description: 关键字（匹配商品名称、商家、单号）
      - name: category
        in: query
        type: string
        required: false
        description: 商品分类精确匹配
      - name: sub_category
        in: query
        type: string
        required: false
        description: 子分类精确匹配
      - name: supplier
        in: query
        type: string
        required: false
        description: 商家来源精确匹配
      - name: price_min
        in: query
        type: number
        required: false
        description: 最低进价
      - name: price_max
        in: query
        type: number
        required: false
        description: 最高进价
      - name: stock_in_start
        in: query
        type: string
        required: false
        description: 入库起始时间 (ISO8601)
      - name: stock_in_end
        in: query
        type: string
        required: false
        description: 入库截止时间 (ISO8601)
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
    price_min = request.args.get("price_min", type=float)
    price_max = request.args.get("price_max", type=float)

    items, meta = InventoryService.search_inventory(
        keyword=request.args.get("keyword"),
        category=request.args.get("category"),
        sub_category=request.args.get("sub_category"),
        supplier=request.args.get("supplier"),
        price_min=price_min,
        price_max=price_max,
        stock_in_start=request.args.get("stock_in_start"),
        stock_in_end=request.args.get("stock_in_end"),
        page=page,
        per_page=per_page,
    )
    return success(data=[i.to_dict() for i in items], meta=meta.to_dict())


@inventory_bp.route("/meta/categories", methods=["GET"])
def get_categories():
    """
    获取所有已存在的分类列表
    ---
    tags:
      - 库存管理
    responses:
      200:
        description: 分类列表
    """
    return success(data=InventoryService.get_categories())


@inventory_bp.route("/meta/suppliers", methods=["GET"])
def get_suppliers():
    """
    获取所有商家列表
    ---
    tags:
      - 库存管理
    responses:
      200:
        description: 商家列表
    """
    return success(data=InventoryService.get_suppliers())


@inventory_bp.route("/<int:item_id>", methods=["GET"])
def get_inventory(item_id: int):
    """
    获取单个商品详情
    ---
    tags:
      - 库存管理
    parameters:
      - name: item_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: 商品详情
      404:
        description: 商品不存在
    """
    item = InventoryService.get_inventory(item_id)
    return success(data=item.to_dict())


@inventory_bp.route("/", methods=["POST"])
def create_inventory():
    """
    新增商品入库
    ---
    tags:
      - 库存管理
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required: [name, order_number, category, supplier, size, size_quantity, purchase_price]
          properties:
            name:
              type: string
              description: 商品名称
            image_url:
              type: string
              description: 图片URL
            order_number:
              type: string
              description: 单号（唯一）
            category:
              type: string
              description: 商品分类
            sub_category:
              type: string
              description: 子分类
            supplier:
              type: string
              description: 商家来源
            size:
              type: string
              description: 尺码列表，逗号分隔
            size_quantity:
              type: object
              description: 尺码对应数量
            purchase_price:
              type: number
              description: 进价
    responses:
      201:
        description: 创建成功
      409:
        description: 单号冲突
    """
    data = request.get_json(force=True, silent=True) or {}
    item = InventoryService.create_inventory(data)
    return created(data=item.to_dict())


@inventory_bp.route("/<int:item_id>", methods=["PUT"])
def update_inventory(item_id: int):
    """
    更新商品信息（全量）
    ---
    tags:
      - 库存管理
    parameters:
      - name: item_id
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
    item = InventoryService.update_inventory(item_id, data)
    return success(data=item.to_dict(), message="更新成功")


@inventory_bp.route("/<int:item_id>", methods=["PATCH"])
def patch_inventory(item_id: int):
    """
    部分更新商品信息（仅更新传入字段）
    ---
    tags:
      - 库存管理
    parameters:
      - name: item_id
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
    from app.repositories.inventory_repo import InventoryRepository
    item = InventoryRepository.get_by_id_or_404(item_id)
    data = request.get_json(force=True, silent=True) or {}

    allowed = [
        "name", "image_url", "category", "sub_category",
        "supplier", "size", "size_quantity", "purchase_price",
    ]
    patch_data = {k: v for k, v in data.items() if k in allowed}
    if not patch_data:
        return fail(message="没有可更新的字段")
    item = InventoryRepository.update(item, patch_data)
    return success(data=item.to_dict(), message="更新成功")


@inventory_bp.route("/<int:item_id>", methods=["DELETE"])
def delete_inventory(item_id: int):
    """
    删除商品
    ---
    tags:
      - 库存管理
    parameters:
      - name: item_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: 删除成功
    """
    InventoryService.delete_inventory(item_id)
    return no_content(message="删除成功")
