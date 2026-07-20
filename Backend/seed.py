#!/usr/bin/env python
"""
数据库种子数据（开发用）

用法:
    flask --app app seed
    或:
    python seed.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime, timezone
from app import create_app
from app.extensions import db
from app.models import Inventory, SalesRecord


SAMPLE_DATA = [
    {
        "name": "廓形白衬衫",
        "image_url": "https://picsum.photos/seed/shirt1/400/400",
        "order_number": "IV-2026-001",
        "category": "上衣",
        "sub_category": "衬衫",
        "purchase_price": 89.00,
        "supplier": "杭州织造厂",
        "size": "S,M,L,XL",
        "size_quantity": {"S": 8, "M": 12, "L": 10, "XL": 2},
    },
    {
        "name": "高腰直筒牛仔裤",
        "image_url": "https://picsum.photos/seed/jeans1/400/400",
        "order_number": "IV-2026-002",
        "category": "裤子",
        "sub_category": "牛仔裤",
        "purchase_price": 129.00,
        "supplier": "广州牛仔工坊",
        "size": "S,M,L,XL",
        "size_quantity": {"S": 5, "M": 10, "L": 8, "XL": 6},
    },
    {
        "name": "亚麻茶歇裙",
        "image_url": "https://picsum.photos/seed/dress1/400/400",
        "order_number": "IV-2026-003",
        "category": "裙子",
        "sub_category": "连衣裙",
        "purchase_price": 159.00,
        "supplier": "苏州丝绸行",
        "size": "XS,S,M,L",
        "size_quantity": {"XS": 4, "S": 8, "M": 10, "L": 3},
    },
    {
        "name": "羊毛呢大衣",
        "image_url": "https://picsum.photos/seed/coat1/400/400",
        "order_number": "IV-2026-004",
        "category": "外套",
        "sub_category": "大衣",
        "purchase_price": 399.00,
        "supplier": "海宁皮革城",
        "size": "M,L,XL",
        "size_quantity": {"M": 3, "L": 5, "XL": 2},
    },
    {
        "name": "重磅棉T恤",
        "image_url": "https://picsum.photos/seed/tshirt1/400/400",
        "order_number": "IV-2026-005",
        "category": "上衣",
        "sub_category": "T恤",
        "purchase_price": 59.00,
        "supplier": "杭州织造厂",
        "size": "S,M,L,XL,XXL",
        "size_quantity": {"S": 10, "M": 15, "L": 12, "XL": 8, "XXL": 4},
    },
    {
        "name": "帆布托特包",
        "image_url": "https://picsum.photos/seed/bag1/400/400",
        "order_number": "IV-2026-006",
        "category": "包",
        "sub_category": "托特包",
        "purchase_price": 79.00,
        "supplier": "义乌箱包城",
        "size": "均码",
        "size_quantity": {"均码": 20},
    },
    {
        "name": "真丝方巾",
        "image_url": "https://picsum.photos/seed/scarf1/400/400",
        "order_number": "IV-2026-007",
        "category": "饰品",
        "sub_category": "方巾",
        "purchase_price": 49.00,
        "supplier": "苏州丝绸行",
        "size": "均码",
        "size_quantity": {"均码": 30},
    },
    {
        "name": "针织开衫",
        "image_url": "https://picsum.photos/seed/cardigan1/400/400",
        "order_number": "IV-2026-008",
        "category": "上衣",
        "sub_category": "开衫",
        "purchase_price": 139.00,
        "supplier": "桐乡毛衫城",
        "size": "M,L,XL",
        "size_quantity": {"M": 8, "L": 6, "XL": 4},
    },
    {
        "name": "皮革乐福鞋",
        "image_url": "https://picsum.photos/seed/shoes1/400/400",
        "order_number": "IV-2026-009",
        "category": "鞋",
        "sub_category": "乐福鞋",
        "purchase_price": 219.00,
        "supplier": "温州鞋都",
        "size": "36,37,38,39,40",
        "size_quantity": {"36": 3, "37": 6, "38": 8, "39": 6, "40": 3},
    },
    {
        "name": "亚麻七分裤",
        "image_url": "https://picsum.photos/seed/pants1/400/400",
        "order_number": "IV-2026-010",
        "category": "裤子",
        "sub_category": "七分裤",
        "purchase_price": 99.00,
        "supplier": "深圳成衣中心",
        "size": "S,M,L",
        "size_quantity": {"S": 7, "M": 14, "L": 9},
    },
]


def seed():
    app = create_app()
    with app.app_context():
        db.create_all()

        if Inventory.query.count() > 0:
            print("[seed] 数据已存在，跳过填充。")
            return

        print("[seed] 开始填充种子数据 ...")
        now = datetime.now(timezone.utc)

        # 入库时间均匀分布在过去 30 天
        import random
        products = []
        for i, item in enumerate(SAMPLE_DATA):
            days_ago = 30 - i * 3
            stock_time = now.replace(day=max(1, now.day - days_ago))
            product = Inventory(
                **item,
                stock_in_time=stock_time,
            )
            db.session.add(product)
            db.session.flush()
            products.append(product)

        # 销售记录
        sales_samples = [
            {"product_idx": 0, "sale_date": "2026-07-18", "amount": 89.00 * 3, "discount": 10.00, "profit": 120.00, "payment_method": "微信支付", "order_number": "ORD-20260718-001", "note": "售出 3 件"},
            {"product_idx": 3, "sale_date": "2026-07-18", "amount": 399.00, "discount": 0, "profit": 150.00, "payment_method": "支付宝", "order_number": "ORD-20260718-002", "note": ""},
            {"product_idx": 1, "sale_date": "2026-07-17", "amount": 129.00 * 2, "discount": 0, "profit": 100.00, "payment_method": "微信支付", "order_number": "ORD-20260717-001", "note": "售出 2 件"},
            {"product_idx": 4, "sale_date": "2026-07-17", "amount": 59.00, "discount": 0, "profit": 20.00, "payment_method": "现金", "order_number": "ORD-20260717-002", "note": ""},
            {"product_idx": 2, "sale_date": "2026-07-16", "amount": 159.00 * 2, "discount": 30.00, "profit": 120.00, "payment_method": "银行卡", "order_number": "ORD-20260716-001", "note": "售出 2 件"},
            {"product_idx": 5, "sale_date": "2026-07-16", "amount": 79.00, "discount": 0, "profit": 30.00, "payment_method": "支付宝", "order_number": "ORD-20260716-002", "note": ""},
            {"product_idx": 6, "sale_date": "2026-07-15", "amount": 49.00 * 3, "discount": 0, "profit": 45.00, "payment_method": "微信支付", "order_number": "ORD-20260715-001", "note": "售出 3 件"},
            {"product_idx": 7, "sale_date": "2026-07-14", "amount": 139.00, "discount": 0, "profit": 50.00, "payment_method": "现金", "order_number": "ORD-20260714-001", "note": ""},
            {"product_idx": 8, "sale_date": "2026-07-13", "amount": 219.00 * 2, "discount": 40.00, "profit": 180.00, "payment_method": "银行卡", "order_number": "ORD-20260713-001", "note": "售出 2 件"},
            {"product_idx": 9, "sale_date": "2026-07-12", "amount": 99.00, "discount": 0, "profit": 35.00, "payment_method": "微信支付", "order_number": "ORD-20260712-001", "note": ""},
            {"product_idx": 0, "sale_date": "2026-07-11", "amount": 89.00 * 2, "discount": 0, "profit": 80.00, "payment_method": "支付宝", "order_number": "ORD-20260711-001", "note": "售出 2 件"},
            {"product_idx": 4, "sale_date": "2026-07-10", "amount": 59.00 * 5, "discount": 20.00, "profit": 110.00, "payment_method": "微信支付", "order_number": "ORD-20260710-001", "note": "售出 5 件"},
        ]

        for s in sales_samples:
            record = SalesRecord(
                product_id=products[s["product_idx"]].id,
                sale_date=s["sale_date"],
                amount=s["amount"],
                discount=s["discount"],
                profit=s["profit"],
                payment_method=s["payment_method"],
                order_number=s["order_number"],
                note=s["note"],
            )
            db.session.add(record)

        db.session.commit()
        print(f"[seed] 完成：{len(products)} 条商品 + {len(sales_samples)} 条销售记录。")


if __name__ == "__main__":
    seed()
