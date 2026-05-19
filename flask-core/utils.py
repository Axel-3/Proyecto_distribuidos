"""
Utilidades compartidas: conexión DB y decoradores de autenticación.
Importar desde cada módulo de rutas.
"""
import os
import jwt
import psycopg2
import psycopg2.extras
from functools import wraps
from flask import g, request, jsonify

DB_CONFIG = {
    'host':     os.environ.get('DB_HOST',     'localhost'),
    'database': os.environ.get('DB_NAME',     'futstore'),
    'user':     os.environ.get('DB_USER',     'futuser'),
    'password': os.environ.get('DB_PASSWORD', 'futpass'),
}

JWT_SECRET = os.environ.get('JWT_SECRET', 'futstore_jwt_secret_2026')


def get_db():
    if 'db' not in g:
        g.db = psycopg2.connect(**DB_CONFIG)
    return g.db


def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def token_required(admin_only=False):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            auth  = request.headers.get('Authorization', '')
            token = auth[7:] if auth.startswith('Bearer ') else ''
            if not token:
                return jsonify({'error': 'Token requerido'}), 401
            try:
                payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
                g.user_id = payload['user_id']
                g.role    = payload['role']
            except jwt.ExpiredSignatureError:
                return jsonify({'error': 'Token expirado'}), 401
            except jwt.InvalidTokenError:
                return jsonify({'error': 'Token inválido'}), 401
            if admin_only and g.role != 'admin':
                return jsonify({'error': 'Acceso denegado: se requiere rol admin'}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


require_auth  = token_required(admin_only=False)
require_admin = token_required(admin_only=True)
