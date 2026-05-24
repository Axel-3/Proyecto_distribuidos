"""
Módulo de Administración de Inventario — Integrante 5: Arturo Iván Pacheco Chavarria
Casos de uso:
  - POST /api/admin/products        →  Registrar nueva playera (solo admin)
  - PUT  /api/admin/products/<id>   →  Actualizar inventario / precio
  - GET  /api/admin/products        →  Listar productos con stock (panel admin)
"""
import psycopg2.extras
from flask import Blueprint, request, jsonify
from utils import get_db, require_admin

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/api/admin/products', methods=['GET'])
@require_admin
def list_products_admin():
    db  = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute('''
        SELECT p.*,
               COALESCE(json_agg(
                   json_build_object('size', ps.size, 'stock', ps.stock)
                   ORDER BY ps.size
               ) FILTER (WHERE ps.id IS NOT NULL), '[]') AS sizes
        FROM products p
        LEFT JOIN product_sizes ps ON p.id = ps.product_id
        GROUP BY p.id
        ORDER BY p.liga, p.team, p.name
    ''')
    return jsonify([dict(p) for p in cur.fetchall()])


@admin_bp.route('/api/admin/products', methods=['POST'])
@require_admin
def create_product():
    data      = request.get_json() or {}
    name      = data.get('name', '').strip()
    team      = data.get('team', '').strip()
    liga      = data.get('liga', '').strip()
    price     = data.get('price', 0)
    image_url = data.get('image_url', '').strip()
    sizes     = data.get('sizes', [])

    if not all([name, team, liga]) or float(price) <= 0:
        return jsonify({'error': 'Datos incompletos o precio inválido'}), 400

    db  = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute(
        'INSERT INTO products (name, team, liga, price, image_url) VALUES (%s,%s,%s,%s,%s) RETURNING id',
        (name, team, liga, float(price), image_url)
    )
    product_id = cur.fetchone()['id']

    for s in sizes:
        cur.execute(
            'INSERT INTO product_sizes (product_id, size, stock) VALUES (%s, %s, %s)',
            (product_id, s['size'], int(s.get('stock', 0)))
        )
    db.commit()
    return jsonify({'message': 'Playera registrada exitosamente', 'id': product_id}), 201


@admin_bp.route('/api/admin/products/<int:product_id>', methods=['PUT'])
@require_admin
def update_product(product_id):
    data = request.get_json() or {}
    db   = get_db()
    cur  = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute('SELECT id FROM products WHERE id = %s', (product_id,))
    if not cur.fetchone():
        return jsonify({'error': 'Producto no encontrado'}), 404

    if 'price' in data:
        cur.execute('UPDATE products SET price = %s WHERE id = %s', (float(data['price']), product_id))
    if 'image_url' in data:
        cur.execute('UPDATE products SET image_url = %s WHERE id = %s', (data['image_url'], product_id))
    if 'sizes' in data:
        for s in data['sizes']:
            cur.execute('''
                INSERT INTO product_sizes (product_id, size, stock) VALUES (%s, %s, %s)
                ON CONFLICT (product_id, size) DO UPDATE SET stock = EXCLUDED.stock
            ''', (product_id, s['size'], int(s['stock'])))

    db.commit()
    return jsonify({'message': 'Producto actualizado correctamente'})
