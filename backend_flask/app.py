from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from datetime import timedelta
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import routes
from routes.auth import auth_bp
from routes.products import products_bp
from routes.orders import orders_bp

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
    app.config['UPLOAD_FOLDER'] = 'uploads'
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
    
    # CORS configuration - allow all origins for development
    CORS(app, origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5000"], 
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
         allow_headers=["Content-Type", "Authorization", "Access-Control-Allow-Credentials"],
         supports_credentials=True)
    
    # Initialize extensions
    jwt = JWTManager(app)
    
    # Create uploads directory if it doesn't exist
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(products_bp, url_prefix='/api/products')
    app.register_blueprint(orders_bp, url_prefix='/api/orders')
    
    # Health check route
    @app.route('/api/health')
    def health_check():
        return jsonify({'status': 'healthy', 'message': 'Mobile E-commerce API is running'})
    
    # Test route to check if all endpoints are accessible
    @app.route('/api/test-all')
    def test_all():
        return jsonify({
            'message': 'All API endpoints are working!',
            'auth': 'Visit /api/auth/test',
            'products': 'Visit /api/products/',
            'health': 'Visit /api/health'
        })
    
    return app

if __name__ == '__main__':
    app = create_app()
    print("Starting Flask server...")
    print("Available routes:")
    print("- http://localhost:5000/api/health")
    print("- http://localhost:5000/api/auth/test")
    print("- http://localhost:5000/api/test-all")
    app.run(debug=True, host='0.0.2.2', port=5000)