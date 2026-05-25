"""
Módulo de Catálogo — Integrante 2: Zair Odin Limon Sosa
Casos de uso:
  - GET /api/catalog           →  Consultar catálogo global
  - GET /api/catalog/filter    →  Filtrar por equipo, liga o talla
  - GET /api/catalog/<id>      →  Detalle de producto (tallas y stock)
"""
import psycopg2.extras
from flask import Blueprint, request, jsonify
from utils import get_db

catalog_bp = Blueprint('catalog', __name__)


@catalog_bp.route('/api/catalog', methods=['GET'])
def get_catalog():
    db  = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute('SELECT * FROM products ORDER BY liga, team, name')
    return jsonify([dict(p) for p in cur.fetchall()])


@catalog_bp.route('/api/catalog/filter', methods=['GET'])
def filter_catalog():
    team  = request.args.get('team',  '').strip()
    liga  = request.args.get('liga',  '').strip()
    talla = request.args.get('talla', '').strip()

    db         = get_db()
    cur        = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    query      = 'SELECT DISTINCT p.* FROM products p'
    conditions = []
    params     = []

    if talla:
        query += ' JOIN product_sizes ps ON p.id = ps.product_id'
        conditions.append('ps.size = %s AND ps.stock > 0')
        params.append(talla)
    if team:
        conditions.append('LOWER(p.team) LIKE %s')
        params.append(f'%{team.lower()}%')
    if liga:
        conditions.append('LOWER(p.liga) LIKE %s')
        params.append(f'%{liga.lower()}%')

    if conditions:
        query += ' WHERE ' + ' AND '.join(conditions)
    query += ' ORDER BY p.liga, p.team, p.name'

    cur.execute(query, params)
    return jsonify([dict(p) for p in cur.fetchall()])


@catalog_bp.route('/api/catalog/<int:product_id>', methods=['GET'])
def get_product(product_id):
    db  = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute('SELECT * FROM products WHERE id = %s', (product_id,))
    product = cur.fetchone()
    if not product:
        return jsonify({'error': 'Producto no encontrado'}), 404

    cur.execute('SELECT size, stock FROM product_sizes WHERE product_id = %s ORDER BY size', (product_id,))
    result          = dict(product)
    result['sizes'] = [dict(s) for s in cur.fetchall()]
    return jsonify(result)
