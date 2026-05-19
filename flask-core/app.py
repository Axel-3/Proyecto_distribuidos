"""
FutStore — Core API
Punto de entrada principal. Registra los blueprints de cada módulo.
"""
import time
import psycopg2
from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash

from utils import DB_CONFIG, close_db
from routes.auth    import auth_bp
from routes.catalog import catalog_bp
from routes.cart    import cart_bp
from routes.orders  import orders_bp
from routes.admin   import admin_bp

app = Flask(__name__)
CORS(app)

app.teardown_appcontext(close_db)

app.register_blueprint(auth_bp)
app.register_blueprint(catalog_bp)
app.register_blueprint(cart_bp)
app.register_blueprint(orders_bp)
app.register_blueprint(admin_bp)


@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'service': 'flask-core'})


def init_admin():
    for attempt in range(15):
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cur  = conn.cursor()
            cur.execute("SELECT id FROM users WHERE email = 'admin@futstore.com'")
            if not cur.fetchone():
                cur.execute(
                    "INSERT INTO users (name, email, password_hash, role) VALUES (%s,%s,%s,%s)",
                    ('Admin FutStore', 'admin@futstore.com', generate_password_hash('admin123'), 'admin')
                )
                conn.commit()
                print('[FutStore] Admin creado: admin@futstore.com / admin123')
            cur.close()
            conn.close()
            return
        except Exception as e:
            print(f'[FutStore] Esperando BD (intento {attempt + 1}): {e}')
            time.sleep(2)


if __name__ == '__main__':
    init_admin()
    app.run(host='0.0.0.0', port=5000, debug=False)
