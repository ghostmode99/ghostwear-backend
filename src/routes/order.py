from flask import Blueprint, jsonify, request, session
from src.models.user import db
from src.models.order import Order, OrderItem
from src.models.cart import CartItem
from src.models.product import Product
from src.routes.auth import login_required, admin_required
import uuid
from datetime import datetime

order_bp = Blueprint('order', __name__)

@order_bp.route('/orders', methods=['GET'])
@login_required
def get_orders():
    """Get user's orders"""
    user_id = session['user_id']
    user_role = session.get('user_role', 'customer')
    
    if user_role == 'admin':
        # Admin can see all orders
        orders = Order.query.order_by(Order.created_at.desc()).all()
    else:
        # Regular users see only their orders
        orders = Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()
    
    return jsonify([order.to_dict() for order in orders])

@order_bp.route('/orders/<int:order_id>', methods=['GET'])
@login_required
def get_order(order_id):
    """Get a specific order"""
    user_id = session['user_id']
    user_role = session.get('user_role', 'customer')
    
    if user_role == 'admin':
        order = Order.query.get_or_404(order_id)
    else:
        order = Order.query.filter_by(id=order_id, user_id=user_id).first_or_404()
    
    return jsonify(order.to_dict())

@order_bp.route('/orders', methods=['POST'])
@login_required
def create_order():
    """Create a new order from cart"""
    data = request.json
    user_id = session['user_id']
    
    # Get cart items
    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    if not cart_items:
        return jsonify({'error': 'Cart is empty'}), 400
    
    # Calculate total
    total_amount = 0
    for item in cart_items:
        if item.product:
            total_amount += item.product.price * item.quantity
    
    # Create order
    order = Order(
        user_id=user_id,
        order_number=f"GW{datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4())[:8].upper()}",
        total_amount=total_amount,
        shipping_address=data.get('shipping_address'),
        billing_address=data.get('billing_address'),
        payment_method=data.get('payment_method'),
        shipping_method=data.get('shipping_method', 'standard'),
        notes=data.get('notes')
    )
    
    db.session.add(order)
    db.session.flush()  # Get the order ID
    
    # Create order items from cart
    for cart_item in cart_items:
        order_item = OrderItem(
            order_id=order.id,
            product_id=cart_item.product_id,
            quantity=cart_item.quantity,
            price=cart_item.product.price,
            size=cart_item.size,
            color=cart_item.color
        )
        db.session.add(order_item)
        
        # Update product stock
        if cart_item.product:
            cart_item.product.stock = max(0, cart_item.product.stock - cart_item.quantity)
    
    # Clear cart
    CartItem.query.filter_by(user_id=user_id).delete()
    
    db.session.commit()
    return jsonify(order.to_dict()), 201

@order_bp.route('/orders/<int:order_id>/status', methods=['PUT'])
@admin_required
def update_order_status(order_id):
    """Update order status (admin only)"""
    order = Order.query.get_or_404(order_id)
    data = request.json
    
    order.status = data.get('status', order.status)
    order.notes = data.get('notes', order.notes)
    
    db.session.commit()
    return jsonify(order.to_dict())

@order_bp.route('/orders/<int:order_id>', methods=['DELETE'])
@admin_required
def cancel_order(order_id):
    """Cancel an order (admin only)"""
    order = Order.query.get_or_404(order_id)
    
    # Restore product stock
    for item in order.order_items:
        if item.product:
            item.product.stock += item.quantity
    
    order.status = 'cancelled'
    db.session.commit()
    
    return jsonify(order.to_dict())

@order_bp.route('/orders/stats', methods=['GET'])
@admin_required
def get_order_stats():
    """Get order statistics (admin only)"""
    total_orders = Order.query.count()
    pending_orders = Order.query.filter_by(status='pending').count()
    processing_orders = Order.query.filter_by(status='processing').count()
    shipped_orders = Order.query.filter_by(status='shipped').count()
    completed_orders = Order.query.filter_by(status='completed').count()
    cancelled_orders = Order.query.filter_by(status='cancelled').count()
    
    total_revenue = db.session.query(db.func.sum(Order.total_amount)).filter(
        Order.status.in_(['completed', 'shipped', 'processing'])
    ).scalar() or 0
    
    return jsonify({
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'shipped_orders': shipped_orders,
        'completed_orders': completed_orders,
        'cancelled_orders': cancelled_orders,
        'total_revenue': total_revenue
    })

