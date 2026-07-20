"""
销售记录 API 测试
"""


class TestSalesCRUD:
    """销售记录 CRUD 测试"""

    def test_create_sales(self, client, sample_inventory):
        resp = client.post("/api/v1/sales/", json={
            "sale_date": "2026-07-18",
            "product_id": sample_inventory.id,
            "amount": 89.00,
            "discount": 0,
            "profit": 35.00,
            "payment_method": "微信支付",
            "note": "test sale",
        })
        assert resp.status_code == 201
        data = resp.get_json()
        assert data["data"]["amount"] == 89.0
        assert data["data"]["payment_method"] == "微信支付"

    def test_list_sales(self, client, sample_sales):
        resp = client.get("/api/v1/sales/")
        assert resp.status_code == 200
        data = resp.get_json()
        assert len(data["data"]) >= 1

    def test_get_sales(self, client, sample_sales):
        resp = client.get(f"/api/v1/sales/{sample_sales.id}")
        assert resp.status_code == 200
        assert resp.get_json()["data"]["id"] == sample_sales.id

    def test_get_sales_404(self, client):
        resp = client.get("/api/v1/sales/99999")
        assert resp.status_code == 404

    def test_update_sales(self, client, sample_sales, sample_inventory):
        resp = client.put(f"/api/v1/sales/{sample_sales.id}", json={
            "sale_date": "2026-07-19",
            "product_id": sample_inventory.id,
            "amount": 100.00,
            "discount": 5.00,
            "profit": 40.00,
            "payment_method": "支付宝",
        })
        assert resp.status_code == 200
        assert resp.get_json()["data"]["amount"] == 100.0

    def test_delete_sales(self, client, sample_sales):
        resp = client.delete(f"/api/v1/sales/{sample_sales.id}")
        assert resp.status_code == 200
        # 再次获取应 404
        resp2 = client.get(f"/api/v1/sales/{sample_sales.id}")
        assert resp2.status_code == 404

    def test_create_sales_missing_amount(self, client, sample_inventory):
        resp = client.post("/api/v1/sales/", json={
            "sale_date": "2026-07-18",
            "product_id": sample_inventory.id,
            "amount": 0,
            "profit": 0,
            "payment_method": "现金",
        })
        assert resp.status_code == 422

    def test_create_sales_invalid_product(self, client):
        resp = client.post("/api/v1/sales/", json={
            "sale_date": "2026-07-18",
            "product_id": 99999,
            "amount": 100,
            "profit": 50,
            "payment_method": "现金",
        })
        assert resp.status_code == 404


class TestSalesSearch:
    """销售记录搜索测试"""

    def test_search_by_payment(self, client, sample_sales):
        resp = client.get("/api/v1/sales/search?payment_method=微信支付")
        assert resp.status_code == 200
        data = resp.get_json()
        assert len(data["data"]) >= 1

    def test_search_by_date_range(self, client, sample_sales):
        resp = client.get("/api/v1/sales/search?sale_date_start=2026-07-15&sale_date_end=2026-07-20")
        assert resp.status_code == 200
        data = resp.get_json()
        assert len(data["data"]) >= 1

    def test_search_by_amount_range(self, client, sample_sales):
        resp = client.get("/api/v1/sales/search?amount_min=200&amount_max=500")
        assert resp.status_code == 200
        data = resp.get_json()
        assert len(data["data"]) >= 1

    def test_search_no_match(self, client, sample_sales):
        resp = client.get("/api/v1/sales/search?payment_method=不存在的支付方式")
        assert resp.status_code == 200
        data = resp.get_json()
        assert len(data["data"]) == 0
