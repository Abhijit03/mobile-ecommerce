# JWT utilities 
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from functools import wraps
from flask import jsonify

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            # You can add admin role checking here
            # For now, we'll just require a valid JWT
            return fn(*args, **kwargs)
        except Exception as e:
            return jsonify({'error': 'Invalid token'}), 401
    return wrapper

def get_current_user_id():
    """Get current user ID from JWT token"""
    try:
        return get_jwt_identity()
    except:
        return None