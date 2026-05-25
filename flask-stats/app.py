import os
import psycopg2
import psycopg2.extras
from flask import Flask, request, jsonify, g
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DB_CONFIG = {
    'host':     os.environ.get('DB_HOST',     'localhost'),
    'database': os.environ.get('DB_NAME',     'futstore'),
    'user':     os.environ.get('DB_USER',     'futuser'),
    'password': os.environ.get('DB_PASSWORD', 'futpass'),
}


def get_db():
    if 'db' not in g:
        g.db = psycopg2.connect(**DB_CONFIG)
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


@app.route('/stats/top-ventas', methods=['GET'])
def top_ventas():
    limit = min(int(request.args.get('limit', 10)), 50)
    db    = get_db()
    cur   = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute('''
        SELECT
            p.id,
            p.name,
            p.team,
            p.liga,
            p.price,
            p.image_url,
            COALESCE(SUM(oi.quantity), 0)::int                    AS total_vendido,
            COALESCE(SUM(oi.quantity * oi.unit_price), 0)::numeric AS ingresos
        FROM products p
        LEFT JOIN order_items oi ON p.id = oi.product_id
        GROUP BY p.id
        ORDER BY total_vendido DESC, ingresos DESC
        LIMIT %s
    ''', (limit,))
    return jsonify([dict(r) for r in cur.fetchall()])


@app.route('/stats/ingresos', methods=['GET'])
def ingresos():
    date_from = request.args.get('from', '2000-01-01')
    date_to   = request.args.get('to',   '2099-12-31')

    db     = get_db()
    cur    = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    params = (date_from + ' 00:00:00', date_to + ' 23:59:59')

    cur.execute('''
        SELECT
            COUNT(DISTINCT id)::int                        AS total_pedidos,
            COALESCE(SUM(total),  0)::numeric(12,2)        AS ingresos_totales,
            COALESCE(AVG(total),  0)::numeric(12,2)        AS ticket_promedio,
            COUNT(DISTINCT user_id)::int                   AS clientes_unicos
        FROM orders
        WHERE created_at BETWEEN %s AND %s
    ''', params)
    summary = dict(cur.fetchone())

    cur.execute('''
        SELECT
            TO_CHAR(created_at, 'YYYY-MM') AS mes,
            COUNT(*)::int                  AS pedidos,
            SUM(total)::numeric(12,2)      AS ingresos
        FROM orders
        WHERE created_at BETWEEN %s AND %s
        GROUP BY mes
        ORDER BY mes DESC
        LIMIT 12
    ''', params)
    breakdown = [dict(r) for r in cur.fetchall()]

    return jsonify({'summary': summary, 'breakdown': breakdown})

# ====== SE AGREGÓ ESTA NUEVA RUTA (MEJORA BACKEND RECOMENDADA) ======
@app.route('/stats/por-liga', methods=['GET'])
def por_liga():
    db  = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute('''
        SELECT p.liga,
               COALESCE(SUM(oi.quantity), 0)::int                        AS unidades,
               COALESCE(SUM(oi.quantity * oi.unit_price), 0)::numeric(12,2) AS ingresos
        FROM products p
        LEFT JOIN order_items oi ON p.id = oi.product_id
        GROUP BY p.liga
        ORDER BY ingresos DESC
    ''')
    return jsonify(cur.fetchall())

@app.route('/stats/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'flask-stats'})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=False)
