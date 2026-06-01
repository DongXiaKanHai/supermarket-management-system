from flask import Blueprint, request, jsonify
from app.models import db, Employee
import csv
from io import StringIO
from datetime import datetime

employee_bp = Blueprint('employee', __name__)

@employee_bp.route('/api/employees', methods=['GET'])
def get_employees():
    # 查询参数
    search_type = request.args.get('type', '')  # 查询类型：search, range
    field = request.args.get('field', '')  # 查询字段
    value = request.args.get('value', '')  # 查询值
    value2 = request.args.get('value2', '')  # 范围查询结束值
    
    query = Employee.query
    
    if search_type == 'search' and field and value:
        # 智能搜索：先尝试精确匹配，无结果则模糊匹配
        if field == 'name':
            exact_query = Employee.query.filter_by(name=value)
            if exact_query.first():
                query = exact_query
            else:
                query = Employee.query.filter(Employee.name.like(f'%{value}%'))
        elif field == 'position':
            exact_query = Employee.query.filter_by(position=value)
            if exact_query.first():
                query = exact_query
            else:
                query = Employee.query.filter(Employee.position.like(f'%{value}%'))
        elif field == 'department':
            exact_query = Employee.query.filter_by(department=value)
            if exact_query.first():
                query = exact_query
            else:
                query = Employee.query.filter(Employee.department.like(f'%{value}%'))
        elif field == 'email':
            exact_query = Employee.query.filter_by(email=value)
            if exact_query.first():
                query = exact_query
            else:
                query = Employee.query.filter(Employee.email.like(f'%{value}%'))
        elif field == 'status':
            query = Employee.query.filter_by(status=value)
    elif search_type == 'range' and field and value and value2:
        # 范围查询
        if field == 'salary':
            query = query.filter(Employee.salary >= float(value), Employee.salary <= float(value2))
        elif field == 'hire_date':
            query = query.filter(Employee.hire_date >= value, Employee.hire_date <= value2)
        elif field == 'created_at':
            query = query.filter(Employee.created_at >= value, Employee.created_at <= value2)
    
    employees = query.all()
    return jsonify([e.to_dict() for e in employees])

@employee_bp.route('/api/employees/<int:id>', methods=['GET'])
def get_employee(id):
    employee = Employee.query.get_or_404(id)
    return jsonify(employee.to_dict())

@employee_bp.route('/api/employees', methods=['POST'])
def create_employee():
    data = request.get_json()
    hire_date = datetime.strptime(data['hire_date'], '%Y-%m-%d').date() if data.get('hire_date') else None
    employee = Employee(
        name=data['name'],
        position=data.get('position'),
        phone=data.get('phone'),
        email=data.get('email'),
        department=data.get('department'),
        salary=data.get('salary'),
        hire_date=hire_date,
        status=data.get('status', 'active')
    )
    db.session.add(employee)
    db.session.commit()
    return jsonify(employee.to_dict()), 201

@employee_bp.route('/api/employees/<int:id>', methods=['PUT'])
def update_employee(id):
    employee = Employee.query.get_or_404(id)
    data = request.get_json()
    employee.name = data.get('name', employee.name)
    employee.position = data.get('position', employee.position)
    employee.phone = data.get('phone', employee.phone)
    employee.email = data.get('email', employee.email)
    employee.department = data.get('department', employee.department)
    employee.salary = data.get('salary', employee.salary)
    if data.get('hire_date'):
        employee.hire_date = datetime.strptime(data['hire_date'], '%Y-%m-%d').date()
    employee.status = data.get('status', employee.status)
    db.session.commit()
    return jsonify(employee.to_dict())

@employee_bp.route('/api/employees/<int:id>', methods=['DELETE'])
def delete_employee(id):
    employee = Employee.query.get_or_404(id)
    db.session.delete(employee)
    db.session.commit()
    return jsonify({'message': '员工已删除'}), 200

@employee_bp.route('/api/employees/export', methods=['GET'])
def export_employees():
    employees = Employee.query.all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', '姓名', '职位', '电话', '邮箱', '部门', '薪资', '入职日期', '状态', '创建时间'])
    for e in employees:
        writer.writerow([
            e.id, e.name, e.position, e.phone, e.email, e.department, e.salary,
            e.hire_date, e.status, e.created_at
        ])
    return output.getvalue(), 200, {'Content-Type': 'text/csv', 'Content-Disposition': 'attachment; filename=employees.csv'}