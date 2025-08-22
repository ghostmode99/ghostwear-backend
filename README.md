# GhostWear Backend API

The Flask-based REST API backend for the GhostWear e-commerce platform.

## Features

- 🔐 User authentication and authorization
- 📦 Product management with full CRUD operations
- 🛒 Shopping cart functionality
- 📋 Order processing and management
- 👥 User management with role-based access
- 🗄️ SQLAlchemy ORM with SQLite/PostgreSQL support
- 🌐 CORS support for frontend integration

## Quick Start

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install flask flask-sqlalchemy flask-cors werkzeug

# Run the application
python src/main.py
```

The API will be available at `http://localhost:5000`

## Project Structure

```
src/
├── main.py              # Application entry point
├── models/              # Database models
│   ├── user.py         # User model
│   ├── product.py      # Product model
│   ├── order.py        # Order model
│   └── cart.py         # Cart model
├── routes/              # API route handlers
│   ├── auth.py         # Authentication routes
│   ├── product.py      # Product routes
│   ├── cart.py         # Cart routes
│   ├── order.py        # Order routes
│   └── user.py         # User routes
└── static/             # Static files (if needed)
```

## Environment Variables

Create a `.env` file or set environment variables:

```env
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///ghostwear.db
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/admin-login` - Admin login
- `POST /api/auth/logout` - Logout
- `GET /api/auth/me` - Get current user

### Products
- `GET /api/products` - Get all products
- `GET /api/products/{id}` - Get product by ID
- `POST /api/products` - Create product (admin)
- `PUT /api/products/{id}` - Update product (admin)
- `DELETE /api/products/{id}` - Delete product (admin)

### Shopping Cart
- `GET /api/cart` - Get user's cart
- `POST /api/cart` - Add item to cart
- `PUT /api/cart/{item_id}` - Update cart item
- `DELETE /api/cart/{item_id}` - Remove from cart

### Orders
- `GET /api/orders` - Get user's orders
- `POST /api/orders` - Create new order
- `PUT /api/orders/{id}/status` - Update order status (admin)

### Users (Admin only)
- `GET /api/users` - Get all users
- `POST /api/users` - Create user
- `PUT /api/users/{id}` - Update user
- `DELETE /api/users/{id}` - Delete user

## Database Models

### User
- Authentication and profile information
- Role-based access (customer/admin)
- Order history relationship

### Product
- Product catalog with pricing and inventory
- Categories and variations (size, color)
- Image URLs and descriptions

### Order
- Order processing and tracking
- Shipping information
- Order items relationship

### Cart
- Shopping cart functionality
- User-specific cart items
- Quantity and variation tracking

## Authentication

The API uses session-based authentication with secure cookies. Users must log in to access protected endpoints.

### Admin Access
Admin users have additional permissions for:
- Product management
- Order management
- User management
- System statistics

## Database Setup

The application automatically creates the database and tables on first run. Sample data is seeded including:

- Admin user: admin@ghostwear.com / admin123
- 6 sample products across categories
- Product variations (sizes, colors)

## Production Deployment

### Environment Setup
```bash
# Install production dependencies
pip install gunicorn psycopg2-binary

# Set production environment variables
export FLASK_ENV=production
export DATABASE_URL=postgresql://user:pass@host:port/db
```

### Database Migration
For production with PostgreSQL:
1. Update `DATABASE_URL` environment variable
2. Run the application to create tables
3. Seed with production data

### Deployment Platforms
- **Heroku**: Add `Procfile` with `web: python src/main.py`
- **Railway**: Automatic detection and deployment
- **Render**: Configure build and start commands
- **DigitalOcean App Platform**: Use App Spec configuration

## Security Features

- Password hashing with Werkzeug
- Session-based authentication
- CORS configuration
- Input validation
- SQL injection protection via SQLAlchemy
- Role-based access control

## Development

### Adding New Endpoints
1. Create route handler in appropriate file under `routes/`
2. Register blueprint in `main.py`
3. Add authentication/authorization as needed
4. Update API documentation

### Database Changes
1. Modify model in `models/` directory
2. Delete existing database file (development only)
3. Restart application to recreate tables

## Testing

```bash
# Test API endpoints
curl http://localhost:5000/api/health
curl http://localhost:5000/api/products
```

## Monitoring and Logging

- Flask development server provides basic logging
- Add production logging with Python's logging module
- Monitor API performance and error rates
- Set up health checks for deployment platforms

