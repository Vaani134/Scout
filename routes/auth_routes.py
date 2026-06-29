"""
routes/auth_routes.py
--------------------
Authentication routes for guest-to-user system.
Handles login, signup, logout, and session management.
"""

import os
import sys
from flask import Blueprint, request, jsonify, session
import bcrypt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db.database import get_connection, log_activity

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate user and create session."""
    data = request.get_json()
    username_or_email = data.get('username_or_email', '').strip()
    password = data.get('password', '')

    if not username_or_email or not password:
        return jsonify({'error': 'Username/email and password are required'}), 400

    conn = get_connection()
    try:
        # Find user by username or email
        user = conn.execute(
            "SELECT id, full_name, username, email, password_hash, role FROM users "
            "WHERE username = ? OR email = ?",
            (username_or_email, username_or_email)
        ).fetchone()

        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401

        # Verify password
        if not bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            return jsonify({'error': 'Invalid credentials'}), 401

        # Create session
        session['user_id'] = user['id']
        session['user_role'] = user['role']
        session['username'] = user['username']

        # Log activity
        log_activity(
            user_id=user['id'],
            activity_type='ACCOUNT',
            action='login',
            details={'username': user['username']},
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )

        return jsonify({
            'success': True,
            'user': {
                'id': user['id'],
                'full_name': user['full_name'],
                'username': user['username'],
                'email': user['email'],
                'role': user['role']
            }
        })
    finally:
        conn.close()


@auth_bp.route('/signup', methods=['POST'])
def signup():
    """Create new user account with role='user'."""
    data = request.get_json()
    full_name = data.get('full_name', '').strip()
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    confirm_password = data.get('confirm_password', '')

    # Validation
    if not all([full_name, username, email, password, confirm_password]):
        return jsonify({'error': 'All fields are required'}), 400

    if password != confirm_password:
        return jsonify({'error': 'Passwords do not match'}), 400

    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    conn = get_connection()
    try:
        # Check if username already exists
        existing = conn.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?",
            (username, email)
        ).fetchone()

        if existing:
            return jsonify({'error': 'Username or email already exists'}), 409

        # Hash password
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        # Create user with role='user'
        conn.execute(
            "INSERT INTO users (full_name, username, email, password_hash, role) "
            "VALUES (?, ?, ?, ?, 'user')",
            (full_name, username, email, password_hash)
        )
        conn.commit()

        # Get the created user
        user = conn.execute(
            "SELECT id, full_name, username, email, role FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        # Create session
        session['user_id'] = user['id']
        session['user_role'] = user['role']
        session['username'] = user['username']

        # Log activity
        log_activity(
            user_id=user['id'],
            activity_type='ACCOUNT',
            action='account_created',
            details={'username': user['username'], 'email': user['email']},
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )

        return jsonify({
            'success': True,
            'user': {
                'id': user['id'],
                'full_name': user['full_name'],
                'username': user['username'],
                'email': user['email'],
                'role': user['role']
            }
        }), 201
    finally:
        conn.close()


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Clear user session."""
    user_id = session.get('user_id')
    username = session.get('username')
    
    # Log activity before clearing session
    if user_id:
        log_activity(
            user_id=user_id,
            activity_type='ACCOUNT',
            action='logout',
            details={'username': username},
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )
    
    session.clear()
    return jsonify({'success': True})


@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    """Get current authenticated user info."""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401

    conn = get_connection()
    try:
        user = conn.execute(
            "SELECT id, full_name, username, email, role FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if not user:
            session.clear()
            return jsonify({'error': 'User not found'}), 404

        return jsonify({
            'user': {
                'id': user['id'],
                'full_name': user['full_name'],
                'username': user['username'],
                'email': user['email'],
                'role': user['role']
            }
        })
    finally:
        conn.close()


@auth_bp.route('/user/search-history', methods=['GET'])
def get_user_search_history():
    """Get search history for current user (or all users if admin)."""
    user_id = session.get('user_id')
    user_role = session.get('user_role')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401

    conn = get_connection()
    try:
        # Admin gets all search history, regular users get only their own
        if user_role == 'admin':
            history = conn.execute(
                "SELECT al.action, al.details_json, al.created_at as timestamp, u.username, u.role "
                "FROM activity_logs al "
                "JOIN users u ON al.user_id = u.id "
                "WHERE al.activity_type = 'SEARCH' "
                "ORDER BY al.created_at DESC"
            ).fetchall()
        else:
            history = conn.execute(
                "SELECT action, details_json, created_at as timestamp FROM activity_logs "
                "WHERE user_id = ? AND activity_type = 'SEARCH' "
                "ORDER BY created_at DESC",
                (user_id,)
            ).fetchall()
        
        # Format for UI
        import json
        formatted_history = []
        for row in history:
            details = json.loads(row['details_json']) if row['details_json'] else {}
            item = {
                'query': details.get('query', ''),
                'timestamp': row['timestamp'],
                'database': details.get('database', 'All'),
                'search_mode': 'Standard',
                'results_count': details.get('result_count')
            }
            if user_role == 'admin':
                item['username'] = row['username']
                item['user_role'] = row['role']
            formatted_history.append(item)
        
        return jsonify({
            'history': formatted_history,
            'is_admin': user_role == 'admin'
        })
    finally:
        conn.close()


@auth_bp.route('/user/download-history', methods=['GET'])
def get_user_download_history():
    """Get download history for current user (or all users if admin)."""
    user_id = session.get('user_id')
    user_role = session.get('user_role')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401

    conn = get_connection()
    try:
        # Admin gets all download history, regular users get only their own
        if user_role == 'admin':
            history = conn.execute(
                "SELECT al.action, al.details_json, al.created_at as timestamp, u.username, u.role "
                "FROM activity_logs al "
                "JOIN users u ON al.user_id = u.id "
                "WHERE al.activity_type = 'DOWNLOAD' "
                "ORDER BY al.created_at DESC"
            ).fetchall()
        else:
            history = conn.execute(
                "SELECT action, details_json, created_at as timestamp FROM activity_logs "
                "WHERE user_id = ? AND activity_type = 'DOWNLOAD' "
                "ORDER BY created_at DESC",
                (user_id,)
            ).fetchall()
        
        # Format for UI
        import json
        formatted_history = []
        for row in history:
            details = json.loads(row['details_json']) if row['details_json'] else {}
            product_names = details.get('product_names', [])
            # For single downloads, show the product name
            # For multi/zip downloads, show count
            if details.get('download_type') == 'single' and product_names:
                display_name = product_names[0]
            else:
                display_name = f"{details.get('number_of_products', 1)} products"
            
            item = {
                'product_name': display_name,
                'sku': '',  # SKU not tracked in cart
                'database': details.get('source_db', ''),
                'download_type': details.get('download_type', 'single'),
                'timestamp': row['timestamp']
            }
            if user_role == 'admin':
                item['username'] = row['username']
                item['user_role'] = row['role']
            formatted_history.append(item)
        
        return jsonify({
            'history': formatted_history,
            'is_admin': user_role == 'admin'
        })
    finally:
        conn.close()


@auth_bp.route('/user/account-activity', methods=['GET'])
def get_user_account_activity():
    """Get account activity for current user (or all users if admin)."""
    user_id = session.get('user_id')
    user_role = session.get('user_role')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401

    conn = get_connection()
    try:
        # Admin gets all account activity, regular users get only their own
        if user_role == 'admin':
            activity = conn.execute(
                "SELECT al.action, al.details_json, al.ip_address, al.created_at as timestamp, u.username, u.role "
                "FROM activity_logs al "
                "JOIN users u ON al.user_id = u.id "
                "WHERE al.activity_type = 'ACCOUNT' "
                "ORDER BY al.created_at DESC"
            ).fetchall()
        else:
            activity = conn.execute(
                "SELECT action, details_json, ip_address, created_at as timestamp FROM activity_logs "
                "WHERE user_id = ? AND activity_type = 'ACCOUNT' "
                "ORDER BY created_at DESC",
                (user_id,)
            ).fetchall()
        
        # Format for UI
        import json
        formatted_activity = []
        for row in activity:
            details = json.loads(row['details_json']) if row['details_json'] else {}
            item = {
                'activity_type': row['action'],
                'action': row['action'],
                'description': details.get('description', row['action']),
                'ip_address': row['ip_address'],
                'timestamp': row['timestamp']
            }
            if user_role == 'admin':
                item['username'] = row['username']
                item['user_role'] = row['role']
            formatted_activity.append(item)
        
        return jsonify({
            'activity': formatted_activity,
            'is_admin': user_role == 'admin'
        })
    finally:
        conn.close()


@auth_bp.route('/log-download', methods=['POST'])
def log_download():
    """Log a download event to activity_logs."""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    product_ids = data.get('product_ids', [])
    product_names = data.get('product_names', [])
    source_db = data.get('source_db', '')
    download_type = data.get('download_type', 'single')
    number_of_products = data.get('number_of_products', 1)
    
    # Log activity
    log_activity(
        user_id=user_id,
        activity_type='DOWNLOAD',
        action=download_type + '_download',
        details={
            'product_ids': product_ids,
            'product_names': product_names,
            'source_db': source_db,
            'download_type': download_type,
            'number_of_products': number_of_products
        },
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent')
    )
    
    return jsonify({'success': True})


@auth_bp.route('/admin/audit-log', methods=['GET'])
def get_admin_audit_log():
    """Get complete audit log for admin view with filtering."""
    user_id = session.get('user_id')
    user_role = session.get('user_role')
    if not user_id or user_role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    # Get filter parameters
    filter_user = request.args.get('user', '')
    filter_activity_type = request.args.get('activity_type', '')
    filter_database = request.args.get('database', '')
    filter_date = request.args.get('date', '')  # today, 7days, 30days, custom
    
    conn = get_connection()
    try:
        import json
        
        # Build base query
        query = """
            SELECT al.id, al.user_id, al.activity_type, al.action, al.details_json, 
                   al.ip_address, al.created_at as timestamp, u.username, u.role
            FROM activity_logs al
            JOIN users u ON al.user_id = u.id
        """
        params = []
        conditions = []
        
        # Apply filters
        if filter_user and filter_user != 'all':
            conditions.append("u.username = ?")
            params.append(filter_user)
        
        if filter_activity_type and filter_activity_type != 'all':
            conditions.append("al.activity_type = ?")
            params.append(filter_activity_type)
        
        if filter_database and filter_database != 'all':
            conditions.append("al.details_json LIKE ?")
            params.append(f'%"database":"{filter_database}"%')
        
        if filter_date:
            from datetime import datetime, timedelta
            now = datetime.now()
            if filter_date == 'today':
                conditions.append("DATE(al.created_at) = DATE('now')")
            elif filter_date == '7days':
                cutoff = (now - timedelta(days=7)).strftime('%Y-%m-%d')
                conditions.append("DATE(al.created_at) >= ?")
                params.append(cutoff)
            elif filter_date == '30days':
                cutoff = (now - timedelta(days=30)).strftime('%Y-%m-%d')
                conditions.append("DATE(al.created_at) >= ?")
                params.append(cutoff)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY al.created_at DESC LIMIT 1000"
        
        audit_log = conn.execute(query, params).fetchall()
        
        # Format for UI
        formatted_log = []
        for row in audit_log:
            details = json.loads(row['details_json']) if row['details_json'] else {}
            
            # Build description based on activity type
            description = row['action']
            database = ''
            
            if row['activity_type'] == 'SEARCH':
                description = f"Search: {details.get('query', '')}"
                database = details.get('database', 'All')
            elif row['activity_type'] == 'DOWNLOAD':
                download_type = details.get('download_type', 'single')
                num_products = details.get('number_of_products', 1)
                if download_type == 'single':
                    product_names = details.get('product_names', [])
                    description = f"Download: {product_names[0] if product_names else 'Product'}"
                else:
                    description = f"Download: {num_products} products ({download_type})"
                database = details.get('source_db', '')
            elif row['activity_type'] == 'ACCOUNT':
                if row['action'] == 'login':
                    description = 'Successful login'
                elif row['action'] == 'logout':
                    description = 'Logged out'
                elif row['action'] == 'account_created':
                    description = 'Account created'
            
            formatted_log.append({
                'id': row['id'],
                'username': row['username'],
                'user_role': row['role'],
                'activity_type': row['activity_type'],
                'action': row['action'],
                'description': description,
                'database': database,
                'timestamp': row['timestamp'],
                'ip_address': row['ip_address']
            })
        
        # Get summary stats
        total_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        
        today_logins = conn.execute(
            "SELECT COUNT(*) FROM activity_logs WHERE activity_type = 'ACCOUNT' AND action = 'login' AND DATE(created_at) = DATE('now')"
        ).fetchone()[0]
        
        today_searches = conn.execute(
            "SELECT COUNT(*) FROM activity_logs WHERE activity_type = 'SEARCH' AND DATE(created_at) = DATE('now')"
        ).fetchone()[0]
        
        today_downloads = conn.execute(
            "SELECT COUNT(*) FROM activity_logs WHERE activity_type = 'DOWNLOAD' AND DATE(created_at) = DATE('now')"
        ).fetchone()[0]
        
        # Get unique users for filter dropdown
        users = conn.execute(
            "SELECT DISTINCT username FROM users ORDER BY username"
        ).fetchall()
        
        return jsonify({
            'audit_log': formatted_log,
            'summary': {
                'total_users': total_users,
                'today_logins': today_logins,
                'today_searches': today_searches,
                'today_downloads': today_downloads
            },
            'filters': {
                'users': [u['username'] for u in users]
            }
        })
    finally:
        conn.close()
