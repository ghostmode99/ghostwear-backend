from flask import Blueprint, jsonify, request
from src.models.user import db
from src.models.product import Product
import json

product_bp = Blueprint('product', __name__)

@product_bp.route('/products', methods=['GET'])
def get_products():
    """Get all products with optional filtering"""
    category = request.args.get('category')
    search = request.args.get('search')
    status = request.args.get('status', 'active')
    
    query = Product.query
    
    if category:
        query = query.filter(Product.category == category)
    
    if search:
        query = query.filter(Product.name.contains(search))
    
    if status:
        query = query.filter(Product.status == status)
    
    products = query.all()
    return jsonify([product.to_dict() for product in products])

@product_bp.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get a single product by ID"""
    product = Product.query.get_or_404(product_id)
    return jsonify(product.to_dict())

@product_bp.route('/products', methods=['POST'])
def create_product():
    """Create a new product"""
    data = request.json
    
    product = Product(
        name=data['name'],
        description=data.get('description', ''),
        price=data['price'],
        category=data['category'],
        stock=data.get('stock', 0),
        image_url=data.get('image_url', ''),
        sizes=json.dumps(data.get('sizes', [])),
        colors=json.dumps(data.get('colors', [])),
        status=data.get('status', 'active')
    )
    
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_dict()), 201

@product_bp.route('/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    """Update an existing product"""
    product = Product.query.get_or_404(product_id)
    data = request.json
    
    product.name = data.get('name', product.name)
    product.description = data.get('description', product.description)
    product.price = data.get('price', product.price)
    product.category = data.get('category', product.category)
    product.stock = data.get('stock', product.stock)
    product.image_url = data.get('image_url', product.image_url)
    product.status = data.get('status', product.status)
    
    if 'sizes' in data:
        product.sizes = json.dumps(data['sizes'])
    if 'colors' in data:
        product.colors = json.dumps(data['colors'])
    
    db.session.commit()
    return jsonify(product.to_dict())

@product_bp.route('/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """Delete a product"""
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    return '', 204

@product_bp.route('/products/categories', methods=['GET'])
def get_categories():
    """Get all unique product categories"""
    categories = db.session.query(Product.category).distinct().all()
    return jsonify([category[0] for category in categories])

@product_bp.route('/products/featured', methods=['GET'])
def get_featured_products():
    """Get featured products (first 6 active products)"""
    products = Product.query.filter_by(status='active').limit(6).all()
    return jsonify([product.to_dict() for product in products])

