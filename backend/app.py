from flask import Flask, request, jsonify, session
from flask_cors import CORS
from functools import wraps
from backend.models import init_db, authenticate_user, get_admin_stats, hash_password
from backend.config import Config
import os

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY
CORS(app, supports_credentials=True)  # For frontend cookies/session

# Init DB on start
init_db()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session['role'] != 'admin':
            return jsonify({'error': 'Admin only'}), 403
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/v1/auth/login', methods=['POST'])
def api_login():
    data = request.json
    user = authenticate_user(data['username'], data['password'])
    if user:
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        session['full_name'] = user['full_name'] or user['username']
        return jsonify({
            'success': True,
            'user': {
                'id': user['id'],
                'username': user['username'],
                'role': user['role'],
                'full_name': session['full_name']
            }
        })
    return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/v1/auth/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'success': True})

@app.route('/api/v1/auth/register', methods=['POST'])
def api_register():
    data = request.json
    # Implementation similar to original (hash + insert student)
    # TODO: Add full logic from models
    return jsonify({'success': True, 'message': 'Register endpoint'})

@app.route('/api/v1/admin/stats', methods=['GET'])
@login_required
@admin_required
def api_admin_stats():
    stats = get_admin_stats()
    return jsonify(stats)

# More API endpoints to be added: /api/v1/exams, /api/v1/student/dashboard etc.

@app.route('/health')
def health():
    return jsonify({'status': 'Backend API ready'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
