import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from src.models.user import db
from src.models.product import Product
from src.models.order import Order, OrderItem
from src.models.cart import CartItem

# Import all blueprints
from src.routes.user import user_bp
from src.routes.auth import auth_bp
from src.routes.product import product_bp
from src.routes.cart import cart_bp
from src.routes.order import order_bp

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# Enable CORS for all routes
CORS(app, supports_credentials=True, origins='*')

# Register all blueprints
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(auth_bp, url_prefix='/api')
app.register_blueprint(product_bp, url_prefix='/api')
app.register_blueprint(cart_bp, url_prefix='/api')
app.register_blueprint(order_bp, url_prefix='/api')

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Initialize database and seed data
with app.app_context():
    db.create_all()
    
    # Seed initial products if none exist
    if Product.query.count() == 0:
        sample_products = [
            {
                'name': 'Ghost Oversized Hoodie',
                'description': 'Premium oversized hoodie with minimalist ghost design. Made from 100% organic cotton for ultimate comfort.',
                'price': 89.99,
                'category': 'Clothing',
                'stock': 45,
                'image_url': '/api/placeholder/400/400',
                'sizes': '["XS", "S", "M", "L", "XL", "XXL"]',
                'colors': '["Black", "White", "Gray"]'
            },
            {
                'name': 'Ghost Oversized T-Shirt',
                'description': 'Comfortable oversized t-shirt featuring our signature ghost logo. Perfect for everyday wear.',
                'price': 39.99,
                'category': 'Clothing',
                'stock': 78,
                'image_url': '/api/placeholder/400/400',
                'sizes': '["XS", "S", "M", "L", "XL", "XXL"]',
                'colors': '["Black", "White", "Gray"]'
            },
            {
                'name': 'Ghost Baseball Cap',
                'description': 'Classic baseball cap with embroidered ghost logo. Adjustable strap for perfect fit.',
                'price': 29.99,
                'category': 'Accessories',
                'stock': 23,
                'image_url': '/api/placeholder/400/400',
                'sizes': '["One Size"]',
                'colors': '["Black", "White", "Navy"]'
            },
            {
                'name': 'Ghost Urban Backpack',
                'description': 'Durable urban backpack with multiple compartments. Perfect for daily commute or travel.',
                'price': 79.99,
                'category': 'Accessories',
                'stock': 12,
                'image_url': '/api/placeholder/400/400',
                'sizes': '["One Size"]',
                'colors': '["Black", "Gray"]'
            },
            {
                'name': 'Ghost Crewneck Sweatshirt',
                'description': 'Cozy crewneck sweatshirt with vintage ghost print. Made from premium fleece material.',
                'price': 69.99,
                'category': 'Clothing',
                'stock': 30,
                'image_url': '/api/placeholder/400/400',
                'sizes': '["S", "M", "L", "XL", "XXL"]',
                'colors': '["Black", "White", "Heather Gray"]'
            },
            {
                'name': 'Ghost Beanie',
                'description': 'Warm knit beanie with subtle ghost embroidery. Perfect for cold weather.',
                'price': 24.99,
                'category': 'Accessories',
                'stock': 55,
                'image_url': '/api/placeholder/400/400',
                'sizes': '["One Size"]',
                'colors': '["Black", "Gray", "Navy"]'
            }
        ]
        
        for product_data in sample_products:
            product = Product(**product_data)
            db.session.add(product)
        
        db.session.commit()
        print("Sample products added to database")

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
            return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return {'status': 'healthy', 'message': 'GhostWear API is running'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
