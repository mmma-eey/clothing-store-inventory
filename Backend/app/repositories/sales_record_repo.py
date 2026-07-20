"""
销售记录数据访问层 (SalesRecordRepository)

职责：封装对 SalesRecord 表的 CRUD 与高级查询。
"""

from typing import List, Optional, Tuple
from datetime import date
from app.extensions import db
from app.models.sales_record import SalesRecord
from app.utils.pagination import paginate, PaginationMeta
from app.utils.errors import NotFoundError


class SalesRecordRepository:
    """销售记录表数据访问"""

    @staticmethod
    def get_all_paginated(page: int, per_page: int) -> Tuple[List[SalesRecord], PaginationMeta]:
        query = SalesRecord.query.order_by(
            SalesRecord.sale_date.desc(), SalesRecord.id.desc()
        )
        return paginate(query, page, per_page)

    @staticmethod
    def get_by_id(record_id: int) -> Optional[SalesRecord]:
        return SalesRecord.query.get(record_id)

    @staticmethod
    def get_by_id_or_404(record_id: int) -> SalesRecord:
        item = SalesRecord.query.get(record_id)
        if not item:
            raise NotFoundError(f"销售记录不存在 (id={record_id})")
        return item

    @staticmethod
    def create(data: dict) -> SalesRecord:
        item = SalesRecord(**data)
        db.session.add(item)
        db.session.commit()
        return item

    @staticmethod
    def update(item: SalesRecord, data: dict) -> SalesRecord:
        for key, value in data.items():
            if hasattr(item, key):
                setattr(item, key, value)
        db.session.commit()
        return item

    @staticmethod
    def delete(item: SalesRecord) -> None:
        db.session.delete(item)
        db.session.commit()

    @staticmethod
    def search(
        *,
        product_id: int = None,
        payment_method: str = None,
        sale_date_start: str = None,
        sale_date_end: str = None,
        amount_min: float = None,
        amount_max: float = None,
        page: int = 1,
        per_page: int = 20,
    ) -> Tuple[List[SalesRecord], PaginationMeta]:
        """
        组合搜索销售记录。
        """
        query = SalesRecord.query

        if product_id:
            query = query.filter(SalesRecord.product_id == product_id)
        if payment_method:
            query = query.filter(SalesRecord.payment_method == payment_method)
        if sale_date_start:
            query = query.filter(SalesRecord.sale_date >= sale_date_start)
        if sale_date_end:
            query = query.filter(SalesRecord.sale_date <= sale_date_end)
        if amount_min is not None:
            query = query.filter(SalesRecord.amount >= amount_min)
        if amount_max is not None:
            query = query.filter(SalesRecord.amount <= amount_max)

        query = query.order_by(SalesRecord.sale_date.desc(), SalesRecord.id.desc())
        return paginate(query, page, per_page)
