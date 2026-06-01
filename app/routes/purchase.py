from flask import Blueprint, request, jsonify
from app.models import db, PurchaseOrder, PurchaseOrderItem, Product
import csv
from io import StringIO
from datetime import datetime

purchase_bp = Blueprint('purchase', __name__)

@purchase_bp.route('/api/purchase_orders', methods=['GET'])
def get_purchase_orders():
    # 查询参数
    search_type = request.args.get('type', '')  # 查询类型：search, range
    field = request.args.get('field', '')  # 查询字段
    value = request.args.get('value', '')  # 查询值
    value2 = request.args.get('value2', '')  # 范围查询结束值
    
    query = PurchaseOrder.query
    
    if search_type == 'search' and field and value:
        # 智能搜索：先尝试精确匹配，无结果则模糊匹配
        if field == 'order_no':
            exact_query = PurchaseOrder.query.filter_by(order_no=value)
            if exact_query.first():
                query = exact_query
            else:
                query = PurchaseOrder.query.filter(PurchaseOrder.order_no.like(f'%{value}%'))
        elif field == 'supplier_id':
            query = PurchaseOrder.query.filter_by(supplier_id=int(value))
        elif field == 'employee_id':
            query = PurchaseOrder.query.filter_by(employee_id=int(value))
        elif field == 'status':
            query = PurchaseOrder.query.filter_by(status=value)
        elif field == 'remark':
            query = PurchaseOrder.query.filter(PurchaseOrder.remark.like(f'%{value}%'))
    elif search_type == 'range' and field and value and value2:
        # 范围查询
        if field == 'total_amount':
            query = query.filter(PurchaseOrder.total_amount >= float(value), PurchaseOrder.total_amount <= float(value2))
        elif field == 'order_date':
            query = query.filter(PurchaseOrder.order_date >= value, PurchaseOrder.order_date <= value2)
    
    orders = query.all()
    result = []
    for order in orders:
        order_dict = order.to_dict()
        order_dict['items'] = [item.to_dict() for item in order.items]
        result.append(order_dict)
    return jsonify(result)

@purchase_bp.route('/api/purchase_orders/<int:id>', methods=['GET'])
def get_purchase_order(id):
    order = PurchaseOrder.query.get_or_404(id)
    order_dict = order.to_dict()
    order_dict['items'] = [item.to_dict() for item in order.items]
    return jsonify(order_dict)

@purchase_bp.route('/api/purchase_orders', methods=['POST'])
def create_purchase_order():
    data = request.get_json()
    order_no = f"PO{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    order = PurchaseOrder(
        order_no=order_no,
        supplier_id=data['supplier_id'],
        employee_id=data.get('employee_id'),
        remark=data.get('remark')
    )
    db.session.add(order)
    db.session.flush()
    
    total_amount = 0
    for item_data in data.get('items', []):
        product = Product.query.get(item_data['product_id'])
        amount = item_data['quantity'] * item_data['unit_price']
        item = PurchaseOrderItem(
            order_id=order.id,
            product_id=item_data['product_id'],
            quantity=item_data['quantity'],
            unit_price=item_data['unit_price'],
            amount=amount
        )
        db.session.add(item)
        total_amount += amount
        
        if product:
            product.stock += item_data['quantity']
    
    order.total_amount = total_amount
    order.status = 'completed'
    db.session.commit()
    
    order_dict = order.to_dict()
    order_dict['items'] = [item.to_dict() for item in order.items]
    return jsonify(order_dict), 201

@purchase_bp.route('/api/purchase_orders/<int:id>', methods=['PUT'])
def update_purchase_order(id):
    order = PurchaseOrder.query.get_or_404(id)
    data = request.get_json()
    
    order.supplier_id = data.get('supplier_id', order.supplier_id)
    order.employee_id = data.get('employee_id', order.employee_id)
    order.remark = data.get('remark', order.remark)
    
    total_amount = 0
    for item_data in data.get('items', []):
        item = PurchaseOrderItem.query.filter_by(order_id=id, product_id=item_data['product_id']).first()
        if item:
            product = Product.query.get(item.product_id)
            if product:
                product.stock -= item.quantity
            
            item.quantity = item_data['quantity']
            item.unit_price = item_data['unit_price']
            item.amount = item.quantity * item.unit_price
            
            if product:
                product.stock += item.quantity
            total_amount += item.amount
    
    order.total_amount = total_amount
    db.session.commit()
    
    order_dict = order.to_dict()
    order_dict['items'] = [item.to_dict() for item in order.items]
    return jsonify(order_dict)

@purchase_bp.route('/api/purchase_orders/<int:id>', methods=['DELETE'])
def delete_purchase_order(id):
    order = PurchaseOrder.query.get_or_404(id)
    for item in order.items:
        product = Product.query.get(item.product_id)
        if product:
            product.stock -= item.quantity
    db.session.delete(order)
    db.session.commit()
    return jsonify({'message': '采购单已删除'}), 200

@purchase_bp.route('/api/purchase_orders/export', methods=['GET'])
def export_purchase_orders():
    orders = PurchaseOrder.query.all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['订单号', '供应商', '经办人', '订单日期', '总金额', '状态', '商品名称', '数量', '单价', '金额'])
    
    for order in orders:
        for item in order.items:
            writer.writerow([
                order.order_no,
                order.supplier.name if order.supplier else '',
                order.employee.name if order.employee else '',
                order.order_date,
                order.total_amount,
                order.status,
                item.product.name if item.product else '',
                item.quantity,
                item.unit_price,
                item.amount
            ])
    
    return output.getvalue(), 200, {'Content-Type': 'text/csv', 'Content-Disposition': 'attachment; filename=purchase_orders.csv'}