from flask import Flask
from app.config import Config
from app.models import db

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    
    from app.routes.customer import customer_bp
    from app.routes.product import product_bp
    from app.routes.employee import employee_bp
    from app.routes.purchase import purchase_bp
    from app.routes.statistics import stats_bp
    
    app.register_blueprint(customer_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(purchase_bp)
    app.register_blueprint(stats_bp)
    
    @app.route('/')
    def index():
        from flask import render_template
        return render_template('index.html')
    
    return app