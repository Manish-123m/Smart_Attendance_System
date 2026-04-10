from flask import Blueprint, render_template, session, redirect, url_for, flash
from models.models import (get_student_by_user_id, get_student_subjects,
                            get_attendance_percent, get_attendance_report)

student_bp = Blueprint('student_bp', __name__, url_prefix='/student')


def student_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'student':
            flash('⛔ Student access only.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


@student_bp.route('/portal')
@student_required
def portal():
    student  = get_student_by_user_id(session['user_id'])
    if not student:
        flash('Student record not found.', 'danger')
        return redirect(url_for('auth.logout'))

    subjects = get_student_subjects(student['id'])
    subject_data = []
    for sub in subjects:
        pct = get_attendance_percent(student['id'], sub)
        subject_data.append({
            'subject': sub,
            'percent': pct,
            'warning': pct < 75
        })

    recent = get_attendance_report(student_id=student['id'])[:20]
    return render_template('student_portal.html', student=student,
                           subject_data=subject_data, recent=recent)
