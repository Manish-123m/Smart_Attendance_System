from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.models import get_user_by_username, verify_password

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('auth.home'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        user = get_user_by_username(username)

        if user and verify_password(password, user['password']):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']

            if user['role'] == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif user['role'] == 'teacher':
                return redirect(url_for('attendance_bp.dashboard'))
            else:
                return redirect(url_for('student_bp.portal'))
        else:
            flash('❌ Invalid username or password!', 'danger')

    return render_template('login.html')


@auth_bp.route('/')
def home():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    role = session.get('role')
    if role == 'admin':
        return redirect(url_for('admin.dashboard'))
    elif role == 'teacher':
        return redirect(url_for('attendance_bp.dashboard'))
    else:
        return redirect(url_for('student_bp.portal'))


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('👋 Logged out successfully.', 'info')
    return redirect(url_for('auth.login'))
