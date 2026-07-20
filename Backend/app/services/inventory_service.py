"""
库存业务逻辑层 (InventoryService)

职责：参数验证、数据清洗、业务规则校验，调用 Repository 完成数据操作。
"""

from typing import List, Tuple, Optional, Dict
from app.repositories.inventory_repo import InventoryRepository
from app.models.inventory import Inventory
from app.utils.errors import ValidationError, ConflictError
from app.utils.pagination import PaginationMeta


class InventoryService:
    """库存业务逻辑"""

    CATEGORIES = [
        "裙子", "裤子", "上衣", "外套", "内衣",
        "帽子", "饰品", "鞋", "包", "套装", "其他",
    ]

    @staticmethod
    def validate_sizes(size: str, size_quantity: dict) -> None:
        """校验尺码与数量的对应关系"""
        sizes = [s.strip() for s in size.split(",") if s.strip()]
        if not sizes:
            raise ValidationError("至少需要一个尺码")
        for s in sizes:
            qty = size_quantity.get(s)
            if qty is None:
                raise ValidationError(f"尺码 '{s}' 缺少对应数量")
            if not isinstance(qty, (int, float)) or qty < 0:
                raise ValidationError(f"尺码 '{s}' 的数量必须为非负数")

    @staticmethod
    def prepare_inventory_data(data: dict) -> dict:
        """清洗与校验：提取可用字段，返回可用于创建/更新的 dict"""
        cleaned = {}

        # 必填字段
        cleaned["name"] = (data.get("name") or "").strip()
        if not cleaned["name"]:
            raise ValidationError("商品名称不能为空")

        cleaned["order_number"] = (data.get("order_number") or "").strip()
        if not cleaned["order_number"]:
            raise ValidationError("单号不能为空")

        cleaned["category"] = (data.get("category") or "").strip()
        if not cleaned["category"]:
            raise ValidationError("商品分类不能为空")

        cleaned["supplier"] = (data.get("supplier") or "").strip()
        if not cleaned["supplier"]:
            raise ValidationError("商家来源不能为空")

        cleaned["size"] = (data.get("size") or "").strip()
        if not cleaned["size"]:
            raise ValidationError("尺码不能为空")

        # 进价
        try:
            cleaned["purchase_price"] = float(data.get("purchase_price", 0))
        except (TypeError, ValueError):
            raise ValidationError("进价必须为有效数字")
        if cleaned["purchase_price"] < 0:
            raise ValidationError("进价不能为负数")

        # 图片 URL（选填但保留字段）
        cleaned["image_url"] = (data.get("image_url") or "").strip() or ""

        # 子分类
        cleaned["sub_category"] = (data.get("sub_category") or "").strip() or ""

        # 尺码数量
        size_quantity = data.get("size_quantity", {})
        if not isinstance(size_quantity, dict):
            raise ValidationError("size_quantity 必须为 JSON 对象")
        InventoryService.validate_sizes(cleaned["size"], size_quantity)
        cleaned["size_quantity"] = size_quantity

        return cleaned

    # ======================== API 方法 ========================

    @staticmethod
    def list_inventory(page: int = 1, per_page: int = 20):
        return InventoryRepository.get_all_paginated(page, per_page)

    @staticmethod
    def get_inventory(item_id: int) -> Inventory:
        return InventoryRepository.get_by_id_or_404(item_id)

    @staticmethod
    def create_inventory(data: dict) -> Inventory:
        cleaned = InventoryService.prepare_inventory_data(data)

        # 单号唯一性
        if InventoryRepository.check_order_number(cleaned["order_number"]):
            raise ConflictError(f"单号 '{cleaned['order_number']}' 已存在")

        return InventoryRepository.create(cleaned)

    @staticmethod
    def update_inventory(item_id: int, data: dict) -> Inventory:
        item = InventoryRepository.get_by_id_or_404(item_id)
        cleaned = InventoryService.prepare_inventory_data(data)

        # 单号唯一性检查（排除自身）
        if InventoryRepository.check_order_number(cleaned["order_number"], exclude_id=item_id):
            raise ConflictError(f"单号 '{cleaned['order_number']}' 已存在")

        return InventoryRepository.update(item, cleaned)

    @staticmethod
    def delete_inventory(item_id: int) -> None:
        item = InventoryRepository.get_by_id_or_404(item_id)
        InventoryRepository.delete(item)

    @staticmethod
    def search_inventory(
        keyword: str = None,
        category: str = None,
        sub_category: str = None,
        supplier: str = None,
        price_min: float = None,
        price_max: float = None,
        stock_in_start: str = None,
        stock_in_end: str = None,
        page: int = 1,
        per_page: int = 20,
    ):
        """高级组合搜索"""
        # 校验价格区间
        if price_min is not None and price_max is not None and price_min > price_max:
            raise ValidationError("价格最小值不能大于最大值")
        return InventoryRepository.search(
            keyword=keyword,
            category=category,
            sub_category=sub_category,
            supplier=supplier,
            price_min=price_min,
            price_max=price_max,
            stock_in_start=stock_in_start,
            stock_in_end=stock_in_end,
            page=page,
            per_page=per_page,
        )

    @staticmethod
    def get_categories() -> List[str]:
        return InventoryRepository.get_categories()

    @staticmethod
    def get_suppliers() -> List[str]:
        return InventoryRepository.get_suppliers()
