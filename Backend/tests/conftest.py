import pytest
from app import create_app
from app.extensions import db as _db
from app.models import Inventory, SalesRecord


@pytest.fixture(scope="session")
def app():
    """创建测试 Flask 应用"""
    app = create_app("testing")
    return app


@pytest.fixture(scope="function")
def db(app):
    """每个测试独立数据库"""
    with app.app_context():
        _db.create_all()
        yield _db
        _db.session.rollback()
        _db.drop_all()


@pytest.fixture(scope="function")
def client(app, db):
    """Flask 测试客户端"""
    return app.test_client()


@pytest.fixture(scope="function")
def sample_inventory(db):
    """创建一个示例商品"""
    from datetime import datetime, timezone
    item = Inventory(
        name="测试白衬衫",
        image_url="https://example.com/img.jpg",
        order_number="IV-TEST-001",
        category="上衣",
        sub_category="衬衫",
        purchase_price=89.00,
        supplier="杭州织造厂",
        size="S,M,L",
        size_quantity={"S": 5, "M": 10, "L": 8},
        stock_in_time=datetime.now(timezone.utc),
    )
    db.session.add(item)
    db.session.flush()
    return item


@pytest.fixture(scope="function")
def sample_sales(db, sample_inventory):
    """创建一个示例销售记录"""
    from datetime import date
    record = SalesRecord(
        product_id=sample_inventory.id,
        sale_date=date(2026, 7, 18),
        amount=267.00,
        discount=10.00,
        profit=120.00,
        payment_method="微信支付",
        order_number="ORD-TEST-001",
        note="三件售出",
    )
    db.session.add(record)
    db.session.flush()
    return record
