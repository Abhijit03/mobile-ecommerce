# Auth routes 
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import bcrypt
import logging
from models.user_model import User
from utils.db import get_db_connection

auth_bp = Blueprint('auth', __name__)

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        logger.info("=== REGISTER ENDPOINT HIT ===")
        data = request.get_json()
        logger.debug(f"Request data: {data}")
        
        if not data:
            logger.error("No JSON data received")
            return jsonify({'error': 'No JSON data received'}), 400
            
        email = data.get('email')
        password = data.get('password')
        name = data.get('name')
        
        logger.debug(f"Extracted fields - Email: {email}, Name: {name}, Password: {'*' * len(password) if password else 'None'}")
        
        if not email or not password or not name:
            logger.error("Missing required fields")
            return jsonify({'error': 'All fields are required'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if user already exists
        logger.debug("Checking if user exists...")
        cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            logger.error(f"User already exists with email: {email}")
            conn.close()
            return jsonify({'error': 'User already exists'}), 400
        
        # Hash password
        logger.debug("Hashing password...")
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        logger.debug("Password hashed successfully")
        
        # Create user
        logger.debug("Creating user in database...")
        cursor.execute(
            'INSERT INTO users (email, password, name) VALUES (?, ?, ?)',
            (email, hashed_password, name)
        )
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        logger.debug(f"User created with ID: {user_id}")
        
        # Create access token
        logger.debug("Creating access token...")
        access_token = create_access_token(identity=user_id)
        logger.debug("Access token created successfully")
        
        response_data = {
            'message': 'User created successfully',
            'access_token': access_token,
            'user': {
                'id': user_id,
                'email': email,
                'name': name
            }
        }
        
        logger.info(f"Registration successful for user: {email}")
        logger.debug(f"Response data: {response_data}")
        
        return jsonify(response_data), 201
        
    except Exception as e:
        logger.error(f"Registration error: {str(e)}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        logger.info("=== LOGIN ENDPOINT HIT ===")
        data = request.get_json()
        logger.debug(f"Request data: {data}")
        
        if not data:
            logger.error("No JSON data received")
            return jsonify({'error': 'No JSON data received'}), 400
            
        email = data.get('email')
        password = data.get('password')
        
        logger.debug(f"Extracted fields - Email: {email}, Password: {'*' * len(password) if password else 'None'}")
        
        if not email or not password:
            logger.error("Email or password missing")
            return jsonify({'error': 'Email and password are required'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get user
        logger.debug(f"Querying user with email: {email}")
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        
        if not user:
            logger.error(f"No user found with email: {email}")
            return jsonify({'error': 'Invalid credentials'}), 401
        
        logger.debug(f"User found: {user['id']} - {user['name']}")
        logger.debug("Checking password...")
        
        # Convert string to bytes for bcrypt if needed
        stored_password = user['password']
        if isinstance(stored_password, str):
            stored_password = stored_password.encode('utf-8')
        
        if not bcrypt.checkpw(password.encode('utf-8'), stored_password):
            logger.error("Password does not match")
            return jsonify({'error': 'Invalid credentials'}), 401
        
        logger.debug("Password verified successfully")
        
        # Create access token
        access_token = create_access_token(identity=user['id'])
        logger.debug("Access token created successfully")
        
        response_data = {
            'access_token': access_token,
            'user': {
                'id': user['id'],
                'email': user['email'],
                'name': user['name']
            }
        }
        
        logger.info(f"Login successful for user: {email}")
        logger.debug(f"Response data: {response_data}")
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    try:
        user_id = get_jwt_identity()
        logger.debug(f"Profile requested for user ID: {user_id}")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, email, name FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        
        if not user:
            logger.error(f"User not found with ID: {user_id}")
            return jsonify({'error': 'User not found'}), 404
            
        user_data = {
            'user': {
                'id': user['id'],
                'email': user['email'],
                'name': user['name']
            }
        }
        
        logger.debug(f"Profile data: {user_data}")
        return jsonify(user_data)
        
    except Exception as e:
        logger.error(f"Profile error: {str(e)}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

# Add a test endpoint to verify the auth blueprint is working
@auth_bp.route('/test', methods=['GET'])
def test():
    return jsonify({'message': 'Auth routes are working!'})