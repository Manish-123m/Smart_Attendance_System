import io
import datetime
import pandas as pd
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, send_file
from models.models import get_attendance_report, get_all_subjects, get_all_students

report_bp = Blueprint('report_bp', __name__, url_prefix='/reports')


def teacher_or_admin(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') not in ('admin', 'teacher'):
            flash('⛔ Access denied.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


@report_bp.route('/')
@teacher_or_admin
def reports():
    date_filter    = request.args.get('date', '')
    subject_filter = request.args.get('subject', '')
    rows    = get_attendance_report(date_filter or None, subject_filter or None)
    subjects = get_all_subjects()
    return render_template('report.html', rows=rows, subjects=subjects,
                           date_filter=date_filter, subject_filter=subject_filter)


@report_bp.route('/download')
@teacher_or_admin
def download():
    date_filter    = request.args.get('date', '')
    subject_filter = request.args.get('subject', '')
    rows = get_attendance_report(date_filter or None, subject_filter or None)

    data = [{
        'Name':    r['name'],
        'Roll No': r['roll_no'],
        'Branch':  r['branch'],
        'Subject': r['subject'],
        'Date':    r['date'],
        'Time':    r['time'],
        'Status':  r['status']
    } for r in rows]

    df = pd.DataFrame(data)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Attendance')
    output.seek(0)
    filename = f"attendance_{date_filter or 'all'}_{subject_filter or 'all'}.xlsx"
    return send_file(output, as_attachment=True, download_name=filename,
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
