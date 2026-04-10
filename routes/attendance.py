import datetime
from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash
from models.models import (mark_attendance, get_today_attendance, get_all_subjects,
                            get_all_students, get_student_by_id)

attendance_bp = Blueprint('attendance_bp', __name__, url_prefix='/attendance')


def teacher_or_admin(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') not in ('admin', 'teacher'):
            flash('⛔ Teacher access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


@attendance_bp.route('/dashboard')
@teacher_or_admin
def dashboard():
    subjects = get_all_subjects()
    today = datetime.date.today().isoformat()
    return render_template('teacher_dashboard.html', subjects=subjects, today=today)


@attendance_bp.route('/scan', methods=['GET'])
@teacher_or_admin
def scan():
    subjects = get_all_subjects()
    today = datetime.date.today().isoformat()
    return render_template('attendance_scan.html', subjects=subjects, today=today)


@attendance_bp.route('/mark', methods=['POST'])
@teacher_or_admin
def mark():
    data = request.get_json()
    student_id = data.get('student_id')
    subject    = data.get('subject', '').strip()

    if not student_id or not subject:
        return jsonify({'status': 'error', 'message': 'Missing student_id or subject'})

    student = get_student_by_id(int(student_id))
    if not student:
        return jsonify({'status': 'error', 'message': 'Student not found'})

    today    = datetime.date.today().isoformat()
    now_time = datetime.datetime.now().strftime('%H:%M:%S')
    result   = mark_attendance(int(student_id), subject, today, now_time)

    return jsonify({
        'status': result,
        'student_name': student['name'],
        'roll_no': student['roll_no']
    })


@attendance_bp.route('/live_list')
@teacher_or_admin
def live_list():
    subject = request.args.get('subject', '')
    today   = datetime.date.today().isoformat()
    rows    = get_today_attendance(today, subject)
    data    = [{'name': r['name'], 'roll_no': r['roll_no'],
                'branch': r['branch'], 'time': r['time']} for r in rows]
    return jsonify({'count': len(data), 'records': data})
