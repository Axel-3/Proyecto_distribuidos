"""
Módulo de Carrito de Compras — Integrante 3: Axel Gutierrez Murillo
Casos de uso:
  - GET    /api/cart          →  Ver carrito del usuario
  - POST   /api/cart          →  Agregar producto al carrito
  - DELETE /api/cart/<id>     →  Eliminar producto del carrito
"""
import psycopg2.extras
from flask import Blueprint, request, jsonify, g
from utils import get_db, require_auth

cart_bp = Blueprint('cart', __name__)


@cart_bp.route('/api/cart', methods=['GET'])
@require_auth
def get_cart():
    db  = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute('''
        SELECT ci.id, ci.size, ci.quantity,
               p.id AS product_id, p.name, p.team, p.price, p.image_url
        FROM cart_items ci
        JOIN products p ON ci.product_id = p.id
        WHERE ci.user_id = %s
        ORDER BY ci.id
    ''', (g.user_id,))
    items = [dict(i) for i in cur.fetchall()]
    total = sum(float(i['price']) * i['quantity'] for i in items)
    return jsonify({'items': items, 'total': round(total, 2)})


@cart_bp.route('/api/cart', methods=['POST'])
@require_auth
def add_to_cart():
    data       = request.get_json() or {}
    product_id = data.get('product_id')
    size       = data.get('size', '').strip()
    quantity   = int(data.get('quantity', 1))

    if not product_id or not size:
        return jsonify({'error': 'Producto y talla son requeridos'}), 400

    db  = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute('SELECT stock FROM product_sizes WHERE product_id = %s AND size = %s', (product_id, size))
    row = cur.fetchone()
    if not row or row['stock'] < quantity:
        return jsonify({'error': 'Stock insuficiente para esa talla'}), 400

    cur.execute('''
        INSERT INTO cart_items (user_id, product_id, size, quantity) VALUES (%s, %s, %s, %s)
        ON CONFLICT (user_id, product_id, size)
        DO UPDATE SET quantity = cart_items.quantity + EXCLUDED.quantity
    ''', (g.user_id, product_id, size, quantity))
    db.commit()
    return jsonify({'message': 'Producto agregado al carrito'}), 201


@cart_bp.route('/api/cart/<int:item_id>', methods=['DELETE'])
@require_auth
def remove_from_cart(item_id):
    db  = get_db()
    cur = db.cursor()
    cur.execute('DELETE FROM cart_items WHERE id = %s AND user_id = %s', (item_id, g.user_id))
    db.commit()
    return jsonify({'message': 'Producto eliminado del carrito'})
