"""
库存数据访问层 (InventoryRepository)

职责：封装对 Inventory 表的 CRUD 与高级查询，不包含业务逻辑。
"""

from typing import List, Optional, Tuple, Dict
from datetime import datetime, timezone
from sqlalchemy import or_, and_
from app.extensions import db
from app.models.inventory import Inventory
from app.utils.pagination import paginate, PaginationMeta
from app.utils.errors import NotFoundError, ConflictError
from app.utils.response import fail


class InventoryRepository:
    """库存表数据访问"""

    # ======================== 基础操作 ========================

    @staticmethod
    def get_all_paginated(page: int, per_page: int) -> Tuple[List[Inventory], PaginationMeta]:
        """分页获取所有库存"""
        query = Inventory.query.order_by(Inventory.stock_in_time.desc(), Inventory.id.desc())
        return paginate(query, page, per_page)

    @staticmethod
    def get_by_id(item_id: int) -> Optional[Inventory]:
        return Inventory.query.get(item_id)

    @staticmethod
    def get_by_id_or_404(item_id: int) -> Inventory:
        item = Inventory.query.get(item_id)
        if not item:
            raise NotFoundError(f"商品不存在 (id={item_id})")
        return item

    @staticmethod
    def check_order_number(order_number: str, exclude_id: int = None) -> bool:
        """检查单号是否已存在（可用于编辑时排除自身）"""
        q = Inventory.query.filter_by(order_number=order_number)
        if exclude_id:
            q = q.filter(Inventory.id != exclude_id)
        return q.first() is not None

    @staticmethod
    def create(data: dict) -> Inventory:
        item = Inventory(**data)
        db.session.add(item)
        db.session.commit()
        return item

    @staticmethod
    def update(item: Inventory, data: dict) -> Inventory:
        for key, value in data.items():
            if hasattr(item, key):
                setattr(item, key, value)
        db.session.commit()
        return item

    @staticmethod
    def delete(item: Inventory) -> None:
        db.session.delete(item)
        db.session.commit()

    # ======================== 高级查询 ========================

    @staticmethod
    def search(
        *,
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
    ) -> Tuple[List[Inventory], PaginationMeta]:
        """
        组合搜索：关键字模糊匹配 + 分类标签精确匹配 + 价格区间 + 时间区间。

        返回值: (items, meta)
        """
        query = Inventory.query

        # 关键字模糊搜索（商品名称 + 商家来源）
        if keyword and keyword.strip():
            kw = f"%{keyword.strip()}%"
            query = query.filter(
                or_(
                    Inventory.name.ilike(kw),
                    Inventory.supplier.ilike(kw),
                    Inventory.order_number.ilike(kw),
                )
            )

        # 标签精确查询（分类 + 子分类 + 商家）
        if category:
            query = query.filter(Inventory.category == category)
        if sub_category:
            query = query.filter(Inventory.sub_category == sub_category)
        if supplier:
            query = query.filter(Inventory.supplier == supplier)

        # 价格区间
        if price_min is not None:
            query = query.filter(Inventory.purchase_price >= price_min)
        if price_max is not None:
            query = query.filter(Inventory.purchase_price <= price_max)

        # 入库时间区间
        if stock_in_start:
            try:
                start_dt = datetime.fromisoformat(stock_in_start)
                if start_dt.tzinfo is None:
                    from datetime import timezone
                    start_dt = start_dt.replace(tzinfo=timezone.utc)
                query = query.filter(Inventory.stock_in_time >= start_dt)
            except ValueError:
                raise ValueError(f"无效的起始时间格式: {stock_in_start}")
        if stock_in_end:
            try:
                end_dt = datetime.fromisoformat(stock_in_end)
                if end_dt.tzinfo is None:
                    from datetime import timezone
                    end_dt = end_dt.replace(tzinfo=timezone.utc)
                query = query.filter(Inventory.stock_in_time <= end_dt)
            except ValueError:
                raise ValueError(f"无效的结束时间格式: {stock_in_end}")

        query = query.order_by(Inventory.stock_in_time.desc(), Inventory.id.desc())
        return paginate(query, page, per_page)

    @staticmethod
    def get_categories() -> List[str]:
        """返回所有存在的分类列表"""
        rows = (
            db.session.query(Inventory.category)
            .distinct()
            .order_by(Inventory.category)
            .all()
        )
        return [r[0] for r in rows if r[0]]

    @staticmethod
    def get_suppliers() -> List[str]:
        """返回所有商家列表"""
        rows = (
            db.session.query(Inventory.supplier)
            .distinct()
            .order_by(Inventory.supplier)
            .all()
        )
        return [r[0] for r in rows if r[0]]
