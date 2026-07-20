"""
销售记录业务逻辑层 (SalesRecordService)
"""

from app.repositories.sales_record_repo import SalesRecordRepository
from app.repositories.inventory_repo import InventoryRepository
from app.models.sales_record import SalesRecord
from app.utils.errors import ValidationError, NotFoundError


class SalesRecordService:
    """销售记录业务逻辑"""

    PAYMENT_METHODS = [
        "微信支付", "支付宝", "现金", "银行卡",
    ]

    @staticmethod
    def prepare_sales_data(data: dict) -> dict:
        """清洗与校验销售记录数据"""
        cleaned = {}

        # 销售日期
        cleaned["sale_date"] = (data.get("sale_date") or "").strip()
        if not cleaned["sale_date"]:
            raise ValidationError("销售日期不能为空")

        # 商品 ID
        try:
            cleaned["product_id"] = int(data.get("product_id", 0))
        except (TypeError, ValueError):
            raise ValidationError("商品ID必须为整数")

        if cleaned["product_id"] <= 0:
            raise ValidationError("商品ID无效")

        # 校验商品存在
        product = InventoryRepository.get_by_id(cleaned["product_id"])
        if not product:
            raise NotFoundError(f"商品不存在 (id={cleaned['product_id']})")

        # 金额
        try:
            cleaned["amount"] = float(data.get("amount", 0))
        except (TypeError, ValueError):
            raise ValidationError("销售金额必须为有效数字")
        if cleaned["amount"] <= 0:
            raise ValidationError("销售金额必须大于 0")

        # 优惠金额
        try:
            cleaned["discount"] = float(data.get("discount", 0))
        except (TypeError, ValueError):
            cleaned["discount"] = 0.0
        if cleaned["discount"] < 0:
            raise ValidationError("优惠金额不能为负数")

        # 利润
        try:
            cleaned["profit"] = float(data.get("profit", 0))
        except (TypeError, ValueError):
            raise ValidationError("利润必须为有效数字")

        # 支付方式
        cleaned["payment_method"] = (data.get("payment_method") or "").strip()
        if not cleaned["payment_method"]:
            raise ValidationError("支付方式不能为空")

        # 可选字段
        cleaned["order_number"] = (data.get("order_number") or "").strip() or None
        cleaned["note"] = (data.get("note") or "").strip() or ""

        return cleaned

    @staticmethod
    def list_sales(page: int = 1, per_page: int = 20):
        return SalesRecordRepository.get_all_paginated(page, per_page)

    @staticmethod
    def get_sales(record_id: int) -> SalesRecord:
        return SalesRecordRepository.get_by_id_or_404(record_id)

    @staticmethod
    def create_sales(data: dict) -> SalesRecord:
        cleaned = SalesRecordService.prepare_sales_data(data)
        return SalesRecordRepository.create(cleaned)

    @staticmethod
    def update_sales(record_id: int, data: dict) -> SalesRecord:
        item = SalesRecordRepository.get_by_id_or_404(record_id)
        cleaned = SalesRecordService.prepare_sales_data(data)
        return SalesRecordRepository.update(item, cleaned)

    @staticmethod
    def delete_sales(record_id: int) -> None:
        item = SalesRecordRepository.get_by_id_or_404(record_id)
        SalesRecordRepository.delete(item)

    @staticmethod
    def search_sales(
        product_id: int = None,
        payment_method: str = None,
        sale_date_start: str = None,
        sale_date_end: str = None,
        amount_min: float = None,
        amount_max: float = None,
        page: int = 1,
        per_page: int = 20,
    ):
        return SalesRecordRepository.search(
            product_id=product_id,
            payment_method=payment_method,
            sale_date_start=sale_date_start,
            sale_date_end=sale_date_end,
            amount_min=amount_min,
            amount_max=amount_max,
            page=page,
            per_page=per_page,
        )
