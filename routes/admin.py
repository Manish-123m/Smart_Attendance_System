import os
import qrcode
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, send_file
from models.models import (get_all_students, add_student, update_student_qr,
                            delete_student, get_student_by_id)
from config import Config

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('⛔ Admin access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


def generate_qr(student_id, student_name):
    os.makedirs(Config.QR_FOLDER, exist_ok=True)
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(str(student_id))
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    filename = f"student_{student_id}.png"
    path = os.path.join(Config.QR_FOLDER, filename)
    img.save(path)
    return f"static/qrcodes/{filename}"


@admin_bp.route('/')
@admin_required
def dashboard():
    students = get_all_students()
    return render_template('admin_dashboard.html', students=students)


@admin_bp.route('/add_student', methods=['GET', 'POST'])
@admin_required
def add_student_route():
    if request.method == 'POST':
        name     = request.form['name'].strip()
        roll_no  = request.form['roll_no'].strip()
        branch   = request.form['branch'].strip()
        year     = int(request.form['year'])
        username = request.form['username'].strip()
        password = request.form['password'].strip()

        student_id, error = add_student(name, roll_no, branch, year, username, password)
        if error:
            flash(f'❌ Error: {error}', 'danger')
        else:
            qr_path = generate_qr(student_id, name)
            update_student_qr(student_id, qr_path)
            flash(f'✅ Student "{name}" added and QR generated!', 'success')
            return redirect(url_for('admin.dashboard'))

    return render_template('add_student.html')


@admin_bp.route('/delete_student/<int:student_id>', methods=['POST'])
@admin_required
def delete_student_route(student_id):
    delete_student(student_id)
    flash('🗑️ Student deleted.', 'info')
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/qr/<int:student_id>')
@admin_required
def view_qr(student_id):
    student = get_student_by_id(student_id)
    if not student or not student['qr_code_path']:
        flash('QR not found!', 'danger')
        return redirect(url_for('admin.dashboard'))
    return render_template('view_qr.html', student=student)


@admin_bp.route('/download_qr/<int:student_id>')
@admin_required
def download_qr(student_id):
    student = get_student_by_id(student_id)
    if not student or not student['qr_code_path']:
        flash('QR not found!', 'danger')
        return redirect(url_for('admin.dashboard'))
    full_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), student['qr_code_path'])
    return send_file(full_path, as_attachment=True, download_name=f"QR_{student['roll_no']}.png")
