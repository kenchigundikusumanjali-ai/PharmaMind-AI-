from flask import Blueprint, jsonify, request

from backend.billing import checkout_cart
from backend.database import get_connection

api = Blueprint('api', __name__)

@api.route('/api/medicines', methods=['GET'])
def get_medicines():
    conn = get_connection()
    medicines = conn.execute('SELECT * FROM medicines ORDER BY id').fetchall()
    conn.close()
    return jsonify([dict(m) for m in medicines])

@api.route('/api/medicines', methods=['POST'])
def add_medicine():
    data = request.get_json()
    conn = get_connection()
    cursor = conn.execute(
        'INSERT INTO medicines (name, category, stock, price, expiry) VALUES (?, ?, ?, ?, ?)',
        (data['name'], data['category'], data['stock'], data['price'], data.get('expiry', '')),
    )
    conn.commit()
    conn.close()
    return jsonify({'id': cursor.lastrowid, 'message': 'Medicine added'})

@api.route('/api/checkout', methods=['POST'])
def checkout():
    data = request.get_json(silent=True) or {}
    try:
        result = checkout_cart(data.get('items', []), tax_rate=data.get('tax_rate', 0.1))
        return jsonify(result), 200
    except ValueError as exc:
        return jsonify({'success': False, 'error': str(exc)}), 400

