# 蓝染衣橱 · 后端

基于 Flask 的服装店库存管理与销售记账后端 API。

## 快速开始

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python seed.py               # 填充种子数据
python run.py                # 启动开发服务器
```

访问 Swagger 文档: http://localhost:5000/docs/

## 项目结构

```
backend/
├── app/
│   ├── __init__.py          # 应用工厂
│   ├── extensions.py        # Flask 扩展
│   ├── config/              # 多环境配置
│   ├── models/              # SQLAlchemy 数据模型
│   ├── repositories/        # 数据访问层
│   ├── services/            # 业务逻辑层
│   ├── routes/              # API 路由 + Swagger 注解
│   └── utils/               # 工具 & 异常
├── tests/                   # pytest 单元测试
├── seed.py                  # 种子数据脚本
├── run.py                   # 开发入口
└── requirements.txt
```

## 核心 API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/v1/inventory/ | 库存列表（分页） |
| GET | /api/v1/inventory/search | 高级搜索 |
| POST | /api/v1/inventory/ | 新增商品 |
| PUT | /api/v1/inventory/<id> | 更新商品 |
| DELETE | /api/v1/inventory/<id> | 删除商品 |
| GET | /api/v1/sales/ | 销售列表（分页） |
| GET | /api/v1/sales/search | 搜索销售 |
| POST | /api/v1/sales/ | 新增销售 |
| GET | /api/health | 健康检查 |

`/api/v1/inventory/search` 支持的查询参数：

- `keyword` — 模糊匹配名称/商家/单号
- `category` — 精确匹配分类
- `price_min` / `price_max` — 价格区间
- `stock_in_start` / `stock_in_end` — 入库时间区间

## 运行测试

```bash
pytest --cov=app --cov-report=term
```
