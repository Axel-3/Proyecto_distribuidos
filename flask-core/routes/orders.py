"""
Módulo de Procesamiento de Pedidos — Integrante 4: Samuel Mixcoatl Torres Delgadillo
Casos de uso:
  - POST /api/orders/checkout  →  Realizar Checkout (simulación de pago)
  - GET  /api/orders/history   →  Consultar historial de compras
"""
import psycopg2.extras
from flask import Blueprint, request, jsonify, g
from utils import get_db, require_auth

orders_bp = Blueprint('orders', __name__)


@orders_bp.route('/api/orders/checkout', methods=['POST'])
@require_auth
def checkout():
    db  = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute('''
        SELECT ci.product_id, ci.size, ci.quantity, p.price, p.name
        FROM cart_items ci
        JOIN products p ON ci.product_id = p.id
        WHERE ci.user_id = %s
    ''', (g.user_id,))
    items = [dict(i) for i in cur.fetchall()]

    if not items:
        return jsonify({'error': 'El carrito está vacío'}), 400

    total = sum(float(i['price']) * i['quantity'] for i in items)

    cur.execute('INSERT INTO orders (user_id, total) VALUES (%s, %s) RETURNING id', (g.user_id, total))
    order_id = cur.fetchone()['id']

    for item in items:
        cur.execute('''
            INSERT INTO order_items (order_id, product_id, size, quantity, unit_price)
            VALUES (%s, %s, %s, %s, %s)
        ''', (order_id, item['product_id'], item['size'], item['quantity'], item['price']))
        cur.execute('''
            UPDATE product_sizes
            SET stock = GREATEST(0, stock - %s)
            WHERE product_id = %s AND size = %s
        ''', (item['quantity'], item['product_id'], item['size']))

    cur.execute('DELETE FROM cart_items WHERE user_id = %s', (g.user_id,))
    db.commit()
    return jsonify({'message': 'Pedido realizado con éxito', 'order_id': order_id, 'total': round(total, 2)}), 201


@orders_bp.route('/api/orders/history', methods=['GET'])
@require_auth
def order_history():
    db  = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute('''
        SELECT o.id, o.total, o.status, o.created_at,
               json_agg(json_build_object(
                   'name',       p.name,
                   'size',       oi.size,
                   'quantity',   oi.quantity,
                   'unit_price', oi.unit_price
               ) ORDER BY oi.id) AS items
        FROM orders o
        JOIN order_items oi ON o.id = oi.order_id
        JOIN products p     ON oi.product_id = p.id
        WHERE o.user_id = %s
        GROUP BY o.id
        ORDER BY o.created_at DESC
    ''', (g.user_id,))
    return jsonify([dict(o) for o in cur.fetchall()])
