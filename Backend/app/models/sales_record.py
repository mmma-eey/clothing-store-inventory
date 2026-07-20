"""
销售记录表 (SalesRecord) 模型
"""

from datetime import datetime, timezone, date
from app.extensions import db


class SalesRecord(db.Model):
    __tablename__ = "sales_records"

    # -------------------- 主键 --------------------
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # -------------------- 销售信息 --------------------
    sale_date = db.Column(
        db.Date, nullable=False, index=True, default=date.today, comment="销售日期"
    )
    amount = db.Column(
        db.Numeric(10, 2), nullable=False, comment="销售金额"
    )
    discount = db.Column(
        db.Numeric(10, 2), nullable=False, default=0.00, comment="优惠金额"
    )
    profit = db.Column(
        db.Numeric(10, 2), nullable=False, comment="利润"
    )
    payment_method = db.Column(
        db.String(32), nullable=False, comment="支付方式"
    )

    # -------------------- 关联 --------------------
    product_id = db.Column(
        db.Integer,
        db.ForeignKey("inventory.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="商品ID",
    )

    # -------------------- 扩展字段 --------------------
    order_number = db.Column(
        db.String(64), nullable=True, index=True, comment="订单号"
    )
    note = db.Column(db.String(256), nullable=True, default="", comment="备注")

    # -------------------- 时间戳 --------------------
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        comment="创建时间",
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        comment="更新时间",
    )

    # -------------------- 索引 --------------------
    __table_args__ = (
        db.Index("ix_sales_date_amount", "sale_date", "amount"),
        db.Index("ix_sales_payment", "payment_method"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "sale_date": self.sale_date.isoformat() if self.sale_date else None,
            "product_id": self.product_id,
            "product_name": self.product.name if self.product else "",
            "amount": float(self.amount),
            "discount": float(self.discount or 0),
            "profit": float(self.profit),
            "payment_method": self.payment_method,
            "order_number": self.order_number or "",
            "note": self.note or "",
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return f"<SalesRecord {self.id}: ¥{self.amount} on {self.sale_date}>"
