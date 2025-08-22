from flask import Blueprint, jsonify, request, session
from src.models.user import User, db
from functools import wraps

auth_bp = Blueprint('auth', __name__)

def login_required(f):
    """Decorator to require login for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to require admin role for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        
        user = User.query.get(session['user_id'])
        if not user or user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/auth/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.json
    
    # Check if user already exists
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already taken'}), 400
    
    # Create new user
    user = User(
        username=data['username'],
        email=data['email'],
        first_name=data.get('first_name', ''),
        last_name=data.get('last_name', ''),
        phone=data.get('phone', ''),
        role=data.get('role', 'customer')
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    # Log in the user
    session['user_id'] = user.id
    session['user_role'] = user.role
    
    return jsonify({
        'message': 'User registered successfully',
        'user': user.to_dict()
    }), 201

@auth_bp.route('/auth/login', methods=['POST'])
def login():
    """Login user"""
    data = request.json
    
    # Find user by email or username
    user = User.query.filter(
        (User.email == data['email']) | (User.username == data['email'])
    ).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    if user.status != 'active':
        return jsonify({'error': 'Account is not active'}), 401
    
    # Log in the user
    session['user_id'] = user.id
    session['user_role'] = user.role
    
    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict()
    })

@auth_bp.route('/auth/logout', methods=['POST'])
def logout():
    """Logout user"""
    session.clear()
    return jsonify({'message': 'Logged out successfully'})

@auth_bp.route('/auth/me', methods=['GET'])
@login_required
def get_current_user():
    """Get current logged-in user"""
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify(user.to_dict())

@auth_bp.route('/auth/change-password', methods=['POST'])
@login_required
def change_password():
    """Change user password"""
    data = request.json
    user = User.query.get(session['user_id'])
    
    if not user.check_password(data['current_password']):
        return jsonify({'error': 'Current password is incorrect'}), 400
    
    user.set_password(data['new_password'])
    db.session.commit()
    
    return jsonify({'message': 'Password changed successfully'})

@auth_bp.route('/auth/admin-login', methods=['POST'])
def admin_login():
    """Admin login with special credentials"""
    data = request.json
    
    # Check for admin credentials
    if data.get('email') == 'admin@ghostwear.com' and data.get('password') == 'admin123':
        # Create or get admin user
        admin = User.query.filter_by(email='admin@ghostwear.com').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@ghostwear.com',
                first_name='Admin',
                last_name='User',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
        
        session['user_id'] = admin.id
        session['user_role'] = admin.role
        
        return jsonify({
            'message': 'Admin login successful',
            'user': admin.to_dict()
        })
    
    return jsonify({'error': 'Invalid admin credentials'}), 401

