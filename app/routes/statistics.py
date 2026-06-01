from flask import Blueprint, jsonify
from app.models import Employee, Product, PurchaseOrder

stats_bp = Blueprint('statistics', __name__)

@stats_bp.route('/api/statistics/employees', methods=['GET'])
def get_employee_stats():
    total = Employee.query.count()
    active = Employee.query.filter_by(status='active').count()
    departments = {}
    for emp in Employee.query.all():
        dept = emp.department or '未分配'
        departments[dept] = departments.get(dept, 0) + 1
    
    return jsonify({
        'total': total,
        'active': active,
        'departments': departments
    })

@stats_bp.route('/api/statistics/products', methods=['GET'])
def get_product_stats():
    total = Product.query.count()
    total_stock = sum(p.stock for p in Product.query.all())
    total_value = sum(p.stock * p.price for p in Product.query.all())
    low_stock = Product.query.filter(Product.stock <= Product.min_stock).count()
    
    categories = {}
    for p in Product.query.all():
        cat = p.category or '未分类'
        categories[cat] = categories.get(cat, 0) + 1
    
    return jsonify({
        'total': total,
        'total_stock': total_stock,
        'total_value': total_value,
        'low_stock': low_stock,
        'categories': categories
    })

@stats_bp.route('/api/statistics/purchases', methods=['GET'])
def get_purchase_stats():
    total_orders = PurchaseOrder.query.count()
    total_amount = sum(o.total_amount for o in PurchaseOrder.query.all())
    
    status_counts = {}
    for o in PurchaseOrder.query.all():
        status = o.status or '未知'
        status_counts[status] = status_counts.get(status, 0) + 1
    
    return jsonify({
        'total_orders': total_orders,
        'total_amount': total_amount,
        'status_counts': status_counts
    })