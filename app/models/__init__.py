from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .customer import Customer
from .product import Product
from .employee import Employee
from .purchase_order import PurchaseOrder, PurchaseOrderItem