from flask import Blueprint, request, jsonify
from app.models import db, Customer
import csv
from io import StringIO

customer_bp = Blueprint('customer', __name__)

@customer_bp.route('/api/customers', methods=['GET'])
def get_customers():
    # 查询参数
    search_type = request.args.get('type', '')  # 查询类型：search, range
    field = request.args.get('field', '')  # 查询字段
    value = request.args.get('value', '')  # 查询值
    value2 = request.args.get('value2', '')  # 范围查询结束值
    
    query = Customer.query
    
    if search_type == 'search' and field and value:
        # 智能搜索：先尝试精确匹配，无结果则模糊匹配
        if field == 'name':
            exact_query = Customer.query.filter_by(name=value)
            if exact_query.first():
                query = exact_query
            else:
                query = Customer.query.filter(Customer.name.like(f'%{value}%'))
        elif field == 'contact':
            exact_query = Customer.query.filter_by(contact=value)
            if exact_query.first():
                query = exact_query
            else:
                query = Customer.query.filter(Customer.contact.like(f'%{value}%'))
        elif field == 'phone':
            exact_query = Customer.query.filter_by(phone=value)
            if exact_query.first():
                query = exact_query
            else:
                query = Customer.query.filter(Customer.phone.like(f'%{value}%'))
        elif field == 'email':
            exact_query = Customer.query.filter_by(email=value)
            if exact_query.first():
                query = exact_query
            else:
                query = Customer.query.filter(Customer.email.like(f'%{value}%'))
        elif field == 'address':
            query = Customer.query.filter(Customer.address.like(f'%{value}%'))
        elif field == 'type':
            query = Customer.query.filter_by(type=value)
    elif search_type == 'range' and field and value and value2:
        # 范围查询（按创建时间）
        if field == 'created_at':
            query = query.filter(Customer.created_at >= value, Customer.created_at <= value2)
    
    customers = query.all()
    return jsonify([c.to_dict() for c in customers])

@customer_bp.route('/api/customers/<int:id>', methods=['GET'])
def get_customer(id):
    customer = Customer.query.get_or_404(id)
    return jsonify(customer.to_dict())

@customer_bp.route('/api/customers', methods=['POST'])
def create_customer():
    data = request.get_json()
    customer = Customer(
        name=data['name'],
        contact=data.get('contact'),
        phone=data.get('phone'),
        email=data.get('email'),
        address=data.get('address'),
        type=data.get('type', 'supplier')
    )
    db.session.add(customer)
    db.session.commit()
    return jsonify(customer.to_dict()), 201

@customer_bp.route('/api/customers/<int:id>', methods=['PUT'])
def update_customer(id):
    customer = Customer.query.get_or_404(id)
    data = request.get_json()
    customer.name = data.get('name', customer.name)
    customer.contact = data.get('contact', customer.contact)
    customer.phone = data.get('phone', customer.phone)
    customer.email = data.get('email', customer.email)
    customer.address = data.get('address', customer.address)
    customer.type = data.get('type', customer.type)
    db.session.commit()
    return jsonify(customer.to_dict())

@customer_bp.route('/api/customers/<int:id>', methods=['DELETE'])
def delete_customer(id):
    customer = Customer.query.get_or_404(id)
    db.session.delete(customer)
    db.session.commit()
    return jsonify({'message': '客户已删除'}), 200

@customer_bp.route('/api/customers/export', methods=['GET'])
def export_customers():
    customers = Customer.query.all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', '名称', '联系人', '电话', '邮箱', '地址', '类型', '创建时间'])
    for c in customers:
        writer.writerow([
            c.id, c.name, c.contact, c.phone, c.email, c.address, c.type, c.created_at
        ])
    return output.getvalue(), 200, {'Content-Type': 'text/csv', 'Content-Disposition': 'attachment; filename=customers.csv'}