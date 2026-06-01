# 超市进销存管理系统

## 项目概述

本系统是一个基于B/S架构的超市进销存管理系统，使用Python Flask作为后端框架，MySQL作为数据库管理系统。

## 技术栈

- **框架**: Flask 3.1.3
- **数据库**: MySQL + SQLAlchemy
- **前端**: HTML5 + CSS3 + JavaScript
- **环境管理**: python-dotenv

## 项目功能

### A. 客户管理
1. 录入客户(供应商)数据
2. 查询并列出所有客户信息
3. 修改指定客户信息
4. 删除指定客户数据
5. 导出客户数据到CSV报表

### B. 商品管理
1. 录入商品数据
2. 查询并列出所有商品信息
3. 修改指定商品信息
4. 删除指定商品数据
5. 导出商品数据到CSV报表

### C. 员工管理
1. 录入员工数据
2. 查询并列出所有员工信息
3. 修改指定员工信息
4. 删除指定员工数据
5. 导出员工数据到CSV报表

### D. 采购管理
1. 录入采购清单数据
2. 录入采购明细数据
3. 查询并列出所有采购清单和采购明细信息
4. 修改指定采购清单信息和采购明细信息
5. 删除指定采购清单信息和采购明细信息
6. 导出采购数据到CSV报表

### E. 统计查询
1. 查询所有员工信息并统计
2. 查询所有商品信息并统计
3. 查询所有采购信息并统计

## 项目结构

```
supermarket-management-system/
├── app/
│   ├── __init__.py          # Flask应用工厂
│   ├── config.py            # 配置文件
│   ├── models/              # 数据库模型
│   │   ├── __init__.py
│   │   ├── customer.py      # 客户模型
│   │   ├── product.py       # 商品模型
│   │   ├── employee.py      # 员工模型
│   │   └── purchase_order.py # 采购订单模型
│   ├── routes/              # API路由
│   │   ├── customer.py      # 客户管理API
│   │   ├── product.py       # 商品管理API
│   │   ├── employee.py      # 员工管理API
│   │   ├── purchase.py      # 采购管理API
│   │   └── statistics.py    # 统计查询API
│   ├── templates/           # 前端模板
│   │   └── index.html       # 主页面
│   └── static/              # 静态资源
│       ├── css/
│       └── js/
├── .env                     # 环境变量配置
├── init_db.py               # 数据库初始化脚本
├── run.py                   # 应用启动入口
└── README.md
```

## 安装和运行

### 1. 安装依赖

```bash
pip install flask sqlalchemy pymysql python-dotenv flask-sqlalchemy
```

### 2. 配置环境变量

编辑 `.env` 文件，配置数据库连接信息：

```env
FLASK_APP=app/__init__.py
FLASK_ENV=development
FLASK_DEBUG=True

DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=supermarket_db
```

### 3. 创建数据库

在MySQL中创建数据库：

```sql
CREATE DATABASE supermarket_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. 初始化数据库表

```bash
python init_db.py
```

### 5. 启动应用

```bash
python run.py
```

应用将在 `http://localhost:5000` 启动。

## API接口

### 客户管理

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/customers | 获取客户列表 |
| GET | /api/customers/{id} | 获取单个客户 |
| POST | /api/customers | 创建客户 |
| PUT | /api/customers/{id} | 更新客户 |
| DELETE | /api/customers/{id} | 删除客户 |
| GET | /api/customers/export | 导出CSV |

### 商品管理

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/products | 获取商品列表 |
| GET | /api/products/{id} | 获取单个商品 |
| POST | /api/products | 创建商品 |
| PUT | /api/products/{id} | 更新商品 |
| DELETE | /api/products/{id} | 删除商品 |
| GET | /api/products/export | 导出CSV |

### 员工管理

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/employees | 获取员工列表 |
| GET | /api/employees/{id} | 获取单个员工 |
| POST | /api/employees | 创建员工 |
| PUT | /api/employees/{id} | 更新员工 |
| DELETE | /api/employees/{id} | 删除员工 |
| GET | /api/employees/export | 导出CSV |

### 采购管理

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/purchase_orders | 获取采购订单列表 |
| GET | /api/purchase_orders/{id} | 获取单个采购订单 |
| POST | /api/purchase_orders | 创建采购订单 |
| PUT | /api/purchase_orders/{id} | 更新采购订单 |
| DELETE | /api/purchase_orders/{id} | 删除采购订单 |
| GET | /api/purchase_orders/export | 导出CSV |

### 统计查询

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/statistics/employees | 员工统计 |
| GET | /api/statistics/products | 商品统计 |
| GET | /api/statistics/purchases | 采购统计 |

## 使用说明

1. 启动应用后，访问 `http://localhost:5000`
2. 使用左侧导航菜单切换不同功能模块
3. 支持添加、编辑、删除和查询操作
4. 支持导出数据到CSV文件
5. 首页显示数据统计概览

## 注意事项

- 确保MySQL服务已启动
- 配置正确的数据库连接信息
- 首次运行需要初始化数据库