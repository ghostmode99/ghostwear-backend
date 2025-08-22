from flask import Blueprint, jsonify, request, session
from src.models.user import db
from src.models.cart import CartItem
from src.models.product import Product
from src.routes.auth import login_required

cart_bp = Blueprint('cart', __name__)

@cart_bp.route('/cart', methods=['GET'])
@login_required
def get_cart():
    """Get user's cart items"""
    user_id = session['user_id']
    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    
    total = 0
    items_data = []
    
    for item in cart_items:
        item_data = item.to_dict()
        if item.product:
            total += item.product.price * item.quantity
        items_data.append(item_data)
    
    return jsonify({
        'items': items_data,
        'total': total,
        'count': len(cart_items)
    })

@cart_bp.route('/cart', methods=['POST'])
@login_required
def add_to_cart():
    """Add item to cart"""
    data = request.json
    user_id = session['user_id']
    
    # Check if product exists
    product = Product.query.get(data['product_id'])
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Check if item already exists in cart
    existing_item = CartItem.query.filter_by(
        user_id=user_id,
        product_id=data['product_id'],
        size=data.get('size'),
        color=data.get('color')
    ).first()
    
    if existing_item:
        # Update quantity
        existing_item.quantity += data.get('quantity', 1)
        db.session.commit()
        return jsonify(existing_item.to_dict())
    else:
        # Create new cart item
        cart_item = CartItem(
            user_id=user_id,
            product_id=data['product_id'],
            quantity=data.get('quantity', 1),
            size=data.get('size'),
            color=data.get('color')
        )
        db.session.add(cart_item)
        db.session.commit()
        return jsonify(cart_item.to_dict()), 201

@cart_bp.route('/cart/<int:item_id>', methods=['PUT'])
@login_required
def update_cart_item(item_id):
    """Update cart item quantity"""
    user_id = session['user_id']
    cart_item = CartItem.query.filter_by(id=item_id, user_id=user_id).first_or_404()
    
    data = request.json
    cart_item.quantity = data.get('quantity', cart_item.quantity)
    
    if cart_item.quantity <= 0:
        db.session.delete(cart_item)
    
    db.session.commit()
    return jsonify(cart_item.to_dict() if cart_item.quantity > 0 else {'deleted': True})

@cart_bp.route('/cart/<int:item_id>', methods=['DELETE'])
@login_required
def remove_from_cart(item_id):
    """Remove item from cart"""
    user_id = session['user_id']
    cart_item = CartItem.query.filter_by(id=item_id, user_id=user_id).first_or_404()
    
    db.session.delete(cart_item)
    db.session.commit()
    return '', 204

@cart_bp.route('/cart/clear', methods=['DELETE'])
@login_required
def clear_cart():
    """Clear all items from cart"""
    user_id = session['user_id']
    CartItem.query.filter_by(user_id=user_id).delete()
    db.session.commit()
    return jsonify({'message': 'Cart cleared successfully'})

