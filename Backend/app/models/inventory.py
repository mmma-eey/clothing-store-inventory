"""
库存表 (Inventory) 模型
"""

from datetime import datetime, timezone
from app.extensions import db


class Inventory(db.Model):
    __tablename__ = "inventory"

    # -------------------- 主键 --------------------
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # -------------------- 基本信息 --------------------
    name = db.Column(db.String(128), nullable=False, index=True, comment="商品名称")
    image_url = db.Column(db.String(512), nullable=False, default="", comment="图片URL")
    order_number = db.Column(
        db.String(64), unique=True, nullable=False, index=True, comment="单号（唯一）"
    )

    # -------------------- 分类 --------------------
    category = db.Column(
        db.String(64), nullable=False, index=True, comment="商品分类"
    )
    sub_category = db.Column(
        db.String(64), nullable=True, default="", comment="子分类（细分）"
    )

    # -------------------- 价格 --------------------
    purchase_price = db.Column(
        db.Numeric(10, 2), nullable=False, comment="进价"
    )

    # -------------------- 商家 --------------------
    supplier = db.Column(db.String(128), nullable=False, comment="商家来源")

    # -------------------- 尺码与库存 --------------------
    size = db.Column(
        db.String(256), nullable=False, comment="尺码列表，逗号分隔，如 S,M,L,XL"
    )
    size_quantity = db.Column(
        db.JSON, nullable=False, comment="尺码对应数量，如 {'S':10,'M':15,'L':8}"
    )

    @property
    def total_quantity(self) -> int:
        """计算总库存量"""
        if not self.size_quantity:
            return 0
        return sum(v for v in self.size_quantity.values() if isinstance(v, (int, float)))

    # -------------------- 入库时间 --------------------
    stock_in_time = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        comment="入库时间",
    )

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

    # -------------------- 关联：销售记录 --------------------
    sales_records = db.relationship(
        "SalesRecord",
        backref="product",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    # -------------------- 索引 --------------------
    __table_args__ = (
        db.Index("ix_inventory_category_sub", "category", "sub_category"),
        db.Index("ix_inventory_stock_in_time", "stock_in_time"),
        db.Index("ix_inventory_price", "purchase_price"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "image_url": self.image_url,
            "order_number": self.order_number,
            "category": self.category,
            "sub_category": self.sub_category or "",
            "purchase_price": float(self.purchase_price),
            "supplier": self.supplier,
            "size": self.size,
            "size_quantity": self.size_quantity,
            "total_quantity": self.total_quantity,
            "stock_in_time": self.stock_in_time.isoformat() if self.stock_in_time else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return f"<Inventory {self.id}: {self.name}>"
