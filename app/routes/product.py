from flask import Blueprint, request, jsonify
from app.models import db, Product
import csv
from io import StringIO

product_bp = Blueprint('product', __name__)

@product_bp.route('/api/products', methods=['GET'])
def get_products():
    # 查询参数
    search_type = request.args.get('type', '')  # 查询类型：search, range
    field = request.args.get('field', '')  # 查询字段
    value = request.args.get('value', '')  # 查询值
    value2 = request.args.get('value2', '')  # 范围查询结束值
    
    query = Product.query
    
    if search_type == 'search' and field and value:
        # 智能搜索：先尝试精确匹配，无结果则模糊匹配
        if field == 'name':
            exact_query = Product.query.filter_by(name=value)
            if exact_query.first():
                query = exact_query
            else:
                query = Product.query.filter(Product.name.like(f'%{value}%'))
        elif field == 'code':
            exact_query = Product.query.filter_by(code=value)
            if exact_query.first():
                query = exact_query
            else:
                query = Product.query.filter(Product.code.like(f'%{value}%'))
        elif field == 'category':
            exact_query = Product.query.filter_by(category=value)
            if exact_query.first():
                query = exact_query
            else:
                query = Product.query.filter(Product.category.like(f'%{value}%'))
        elif field == 'supplier_id':
            query = Product.query.filter_by(supplier_id=int(value))
        elif field == 'description':
            query = Product.query.filter(Product.description.like(f'%{value}%'))
    elif search_type == 'range' and field and value and value2:
        # 范围查询
        if field == 'price':
            query = query.filter(Product.price >= float(value), Product.price <= float(value2))
        elif field == 'stock':
            query = query.filter(Product.stock >= int(value), Product.stock <= int(value2))
        elif field == 'created_at':
            query = query.filter(Product.created_at >= value, Product.created_at <= value2)
    
    products = query.all()
    return jsonify([p.to_dict() for p in products])

@product_bp.route('/api/products/<int:id>', methods=['GET'])
def get_product(id):
    product = Product.query.get_or_404(id)
    return jsonify(product.to_dict())

@product_bp.route('/api/products', methods=['POST'])
def create_product():
    data = request.get_json()
    product = Product(
        name=data['name'],
        code=data.get('code'),
        category=data.get('category'),
        unit=data.get('unit', '件'),
        price=data['price'],
        stock=data.get('stock', 0),
        min_stock=data.get('min_stock', 10),
        supplier_id=data.get('supplier_id'),
        description=data.get('description')
    )
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_dict()), 201

@product_bp.route('/api/products/<int:id>', methods=['PUT'])
def update_product(id):
    product = Product.query.get_or_404(id)
    data = request.get_json()
    product.name = data.get('name', product.name)
    product.code = data.get('code', product.code)
    product.category = data.get('category', product.category)
    product.unit = data.get('unit', product.unit)
    product.price = data.get('price', product.price)
    product.stock = data.get('stock', product.stock)
    product.min_stock = data.get('min_stock', product.min_stock)
    product.supplier_id = data.get('supplier_id', product.supplier_id)
    product.description = data.get('description', product.description)
    db.session.commit()
    return jsonify(product.to_dict())

@product_bp.route('/api/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    return jsonify({'message': '商品已删除'}), 200

@product_bp.route('/api/products/export', methods=['GET'])
def export_products():
    products = Product.query.all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', '名称', '编码', '类别', '单位', '价格', '库存', '最低库存', '供应商', '创建时间'])
    for p in products:
        writer.writerow([
            p.id, p.name, p.code, p.category, p.unit, p.price, p.stock, p.min_stock,
            p.supplier.name if p.supplier else '', p.created_at
        ])
    return output.getvalue(), 200, {'Content-Type': 'text/csv', 'Content-Disposition': 'attachment; filename=products.csv'}