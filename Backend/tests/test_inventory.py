"""
库存 API 测试
 - CRUD 全流程
 - 高级搜索（关键字 / 分类 / 价格区间 / 时间区间）
 - 参数校验与错误处理
"""


class TestInventoryCRUD:
    """库存 CRUD 测试"""

    def test_create_inventory(self, client):
        resp = client.post("/api/v1/inventory/", json={
            "name": "测试衬衫",
            "image_url": "https://img.example.com/1.jpg",
            "order_number": "IV-TEST-CRUD-001",
            "category": "上衣",
            "supplier": "杭州织造厂",
            "size": "S,M,L",
            "size_quantity": {"S": 10, "M": 15, "L": 5},
            "purchase_price": 89.00,
            "sub_category": "衬衫",
        })
        assert resp.status_code == 201
        data = resp.get_json()
        assert data["data"]["name"] == "测试衬衫"
        assert data["data"]["total_quantity"] == 30

    def test_create_duplicate_order_number(self, client, sample_inventory):
        resp = client.post("/api/v1/inventory/", json={
            "name": "重复单号测试",
            "image_url": "https://img.example.com/2.jpg",
            "order_number": sample_inventory.order_number,
            "category": "裤子",
            "supplier": "工厂",
            "size": "M",
            "size_quantity": {"M": 1},
            "purchase_price": 50.00,
        })
        assert resp.status_code == 409

    def test_create_validation_error(self, client):
        resp = client.post("/api/v1/inventory/", json={
            "name": "",
            "order_number": "",
            "category": "",
            "supplier": "",
            "size": "",
            "size_quantity": {},
            "purchase_price": -1,
        })
        assert resp.status_code == 422

    def test_list_inventory(self, client, sample_inventory):
        resp = client.get("/api/v1/inventory/")
        assert resp.status_code == 200
        data = resp.get_json()
        assert len(data["data"]) >= 1

    def test_get_inventory(self, client, sample_inventory):
        resp = client.get(f"/api/v1/inventory/{sample_inventory.id}")
        assert resp.status_code == 200
        assert resp.get_json()["data"]["id"] == sample_inventory.id

    def test_get_inventory_404(self, client):
        resp = client.get("/api/v1/inventory/99999")
        assert resp.status_code == 404

    def test_update_inventory(self, client, sample_inventory):
        resp = client.put(f"/api/v1/inventory/{sample_inventory.id}", json={
            "name": "修改后的衬衫",
            "image_url": sample_inventory.image_url,
            "order_number": sample_inventory.order_number,
            "category": "上衣",
            "supplier": "新供应商",
            "size": "M,L",
            "size_quantity": {"M": 20, "L": 10},
            "purchase_price": 99.00,
        })
        assert resp.status_code == 200
        assert resp.get_json()["data"]["name"] == "修改后的衬衫"
        assert resp.get_json()["data"]["supplier"] == "新供应商"

    def test_patch_inventory(self, client, sample_inventory):
        resp = client.patch(f"/api/v1/inventory/{sample_inventory.id}", json={
            "purchase_price": 79.00,
            "name": "Patch 修改名",
        })
        assert resp.status_code == 200
        assert resp.get_json()["data"]["purchase_price"] == 79.0

    def test_delete_inventory(self, client, sample_inventory):
        resp = client.delete(f"/api/v1/inventory/{sample_inventory.id}")
        assert resp.status_code == 200
        resp2 = client.get(f"/api/v1/inventory/{sample_inventory.id}")
        assert resp2.status_code == 404


class TestInventorySearch:
    """高级搜索测试"""

    def test_keyword_search(self, client, sample_inventory):
        resp = client.get("/api/v1/inventory/search?keyword=白衬衫")
        assert resp.status_code == 200
        data = resp.get_json()
        assert len(data["data"]) >= 1
        assert "白衬衫" in data["data"][0]["name"]

    def test_keyword_search_supplier(self, client, sample_inventory):
        resp = client.get("/api/v1/inventory/search?keyword=杭州织造")
        assert resp.status_code == 200
        data = resp.get_json()
        assert len(data["data"]) >= 1

    def test_category_filter(self, client, sample_inventory):
        resp = client.get("/api/v1/inventory/search?category=上衣")
        assert resp.status_code == 200
        data = resp.get_json()
        for item in data["data"]:
            assert item["category"] == "上衣"

    def test_price_range(self, client, sample_inventory):
        resp = client.get("/api/v1/inventory/search?price_min=50&price_max=150")
        assert resp.status_code == 200
        data = resp.get_json()
        for item in data["data"]:
            assert 50 <= item["purchase_price"] <= 150

    def test_price_range_invalid(self, client):
        resp = client.get("/api/v1/inventory/search?price_min=150&price_max=50")
        assert resp.status_code == 422

    def test_no_match(self, client, sample_inventory):
        resp = client.get("/api/v1/inventory/search?keyword=ZZZZNOTFOUNDZZZZ")
        assert resp.status_code == 200
        data = resp.get_json()
        assert len(data["data"]) == 0

    def test_pagination(self, client, sample_inventory):
        resp = client.get("/api/v1/inventory/?page=1&per_page=5")
        assert resp.status_code == 200
        data = resp.get_json()
        assert "meta" in data
        assert data["meta"]["per_page"] == 5

    def test_get_categories(self, client, sample_inventory):
        resp = client.get("/api/v1/inventory/meta/categories")
        assert resp.status_code == 200
        assert "上衣" in resp.get_json()["data"]

    def test_get_suppliers(self, client, sample_inventory):
        resp = client.get("/api/v1/inventory/meta/suppliers")
        assert resp.status_code == 200
        assert "杭州织造厂" in resp.get_json()["data"]


class TestHealthCheck:
    """基础健康检查"""

    def test_health(self, client):
        resp = client.get("/api/health")
        assert resp.status_code == 200
        assert resp.get_json()["status"] == "ok"
