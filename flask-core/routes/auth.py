"""
Módulo de Gestión de Usuarios — Integrante 1: Nancy Bohorquez Oclica
Casos de uso:
  - POST /api/auth/register  →  Registrar usuario
  - POST /api/auth/login     →  Iniciar sesión
"""
import jwt
import psycopg2.extras
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from utils import get_db, JWT_SECRET

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/api/auth/register', methods=['POST'])
def register():
    data     = request.get_json() or {}
    name     = data.get('name', '').strip()
    email    = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not all([name, email, password]):
        return jsonify({'error': 'Todos los campos son requeridos'}), 400

    db  = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute('SELECT id FROM users WHERE email = %s', (email,))
    if cur.fetchone():
        return jsonify({'error': 'El correo ya está registrado'}), 409

    cur.execute(
        'INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s) RETURNING id, name, email, role',
        (name, email, generate_password_hash(password))
    )
    user = dict(cur.fetchone())
    db.commit()

    token = jwt.encode(
        {'user_id': user['id'], 'role': user['role'], 'exp': datetime.utcnow() + timedelta(hours=24)},
        JWT_SECRET, algorithm='HS256'
    )
    return jsonify({'token': token, 'user': user}), 201


@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    data     = request.get_json() or {}
    email    = data.get('email', '').strip().lower()
    password = data.get('password', '')

    db  = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute('SELECT * FROM users WHERE email = %s', (email,))
    user = cur.fetchone()

    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({'error': 'Credenciales incorrectas'}), 401

    token = jwt.encode(
        {'user_id': user['id'], 'role': user['role'], 'exp': datetime.utcnow() + timedelta(hours=24)},
        JWT_SECRET, algorithm='HS256'
    )
    return jsonify({
        'token': token,
        'user':  {'id': user['id'], 'name': user['name'], 'email': user['email'], 'role': user['role']}
    })
