# Orders routes 
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from utils.db import get_db_connection

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/', methods=['POST'])
@jwt_required()
def create_order():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        items = data.get('items', [])
        total_amount = data.get('total_amount')
        shipping_address = data.get('shipping_address')
        
        if not items or not total_amount or not shipping_address:
            return jsonify({'error': 'Items, total amount, and shipping address are required'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Create order
        cursor.execute(
            '''INSERT INTO orders (user_id, total_amount, shipping_address, status) 
               VALUES (?, ?, ?, ?)''',
            (user_id, float(total_amount), shipping_address, 'pending')
        )
        order_id = cursor.lastrowid
        
        # Add order items
        for item in items:
            cursor.execute(
                '''INSERT INTO order_items (order_id, product_id, quantity, price) 
                   VALUES (?, ?, ?, ?)''',
                (order_id, item['product_id'], item['quantity'], item['price'])
            )
            
            # Update product stock
            cursor.execute(
                'UPDATE products SET stock = stock - ? WHERE id = ?',
                (item['quantity'], item['product_id'])
            )
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'message': 'Order created successfully',
            'order_id': order_id
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@orders_bp.route('/', methods=['GET'])
@jwt_required()
def get_orders():
    try:
        user_id = get_jwt_identity()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT o.*, 
                   GROUP_CONCAT(oi.product_id || ':' || oi.quantity || ':' || oi.price) as items
            FROM orders o
            LEFT JOIN order_items oi ON o.id = oi.order_id
            WHERE o.user_id = ?
            GROUP BY o.id
            ORDER BY o.created_at DESC
        ''', (user_id,))
        
        orders = cursor.fetchall()
        conn.close()
        
        orders_list = []
        for order in orders:
            order_dict = dict(order)
            # Parse items string into list of objects
            items = []
            if order_dict['items']:
                for item_str in order_dict['items'].split(','):
                    product_id, quantity, price = item_str.split(':')
                    items.append({
                        'product_id': int(product_id),
                        'quantity': int(quantity),
                        'price': float(price)
                    })
            order_dict['items'] = items
            orders_list.append(order_dict)
        
        return jsonify({'orders': orders_list})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@orders_bp.route('/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    try:
        user_id = get_jwt_identity()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT o.*, 
                   GROUP_CONCAT(oi.product_id || ':' || oi.quantity || ':' || oi.price) as items
            FROM orders o
            LEFT JOIN order_items oi ON o.id = oi.order_id
            WHERE o.id = ? AND o.user_id = ?
            GROUP BY o.id
        ''', (order_id, user_id))
        
        order = cursor.fetchone()
        conn.close()
        
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        order_dict = dict(order)
        # Parse items
        items = []
        if order_dict['items']:
            for item_str in order_dict['items'].split(','):
                product_id, quantity, price = item_str.split(':')
                items.append({
                    'product_id': int(product_id),
                    'quantity': int(quantity),
                    'price': float(price)
                })
        order_dict['items'] = items
        
        return jsonify({'order': order_dict})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500