# app.py
from flask import Flask, render_template, request, redirect, url_for, session, flash
from models import db, Student, Subject, Registration
from datetime import date

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'dev-secret-key'
    db.init_app(app)
    return app

app = create_app()

# Helper
def current_student():
    sid = session.get('student_id')
    if not sid: return None
    return Student.query.get(sid)

# Login 
@app.route('/', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = Student.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session['student_id'] = user.id
            session['role'] = user.role
            flash('Login สำเร็จ', 'success')
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        else:
            flash('Email หรือ Password ไม่ถูกต้อง', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out', 'info')
    return redirect(url_for('login'))

# Student Dashboard 
@app.route('/dashboard')
def dashboard():
    student = current_student()
    if not student or student.role != 'student':
        return redirect(url_for('login'))
    registered_ids = [reg.subject_id_fk for reg in student.registrations]
    available_subjects = Subject.query.filter(~Subject.id.in_(registered_ids)).all()
    return render_template('dashboard.html', student=student, subjects=available_subjects)

@app.route('/subject/<int:subject_id>')
def subject_detail(subject_id):
    student = current_student()
    if not student or student.role != 'student':
        return redirect(url_for('login'))
    subject = Subject.query.get_or_404(subject_id)

    # Check prereq
    prereq_ok, prereq_msg = True, ''
    if subject.prereq_code:
        prereq_sub = Subject.query.filter_by(subject_code=subject.prereq_code).first()
        reg = Registration.query.filter_by(student_id_fk=student.id, subject_id_fk=prereq_sub.id).first() if prereq_sub else None
        if not reg:
            prereq_ok = False
            prereq_msg = f'ต้องลง {prereq_sub.name} ก่อนวิชานี้'

    # Check capacity
    capacity_ok = True
    if subject.capacity != -1 and subject.current_enrolled >= subject.capacity:
        capacity_ok = False

    return render_template('subject_detail.html', student=student, subject=subject,
                           prereq_ok=prereq_ok, prereq_msg=prereq_msg, capacity_ok=capacity_ok)

@app.route('/register/<int:subject_id>', methods=['POST'])
def register_subject(subject_id):
    student = current_student()
    if not student or student.role != 'student':
        return redirect(url_for('login'))
    subject = Subject.query.get_or_404(subject_id)

    if student.age() < 15:
        flash('ต้องมีอายุ ≥ 15 ปี', 'danger')
        return redirect(url_for('subject_detail', subject_id=subject.id))

    if subject.prereq_code:
        prereq_sub = Subject.query.filter_by(subject_code=subject.prereq_code).first()
        reg = Registration.query.filter_by(student_id_fk=student.id, subject_id_fk=prereq_sub.id).first() if prereq_sub else None
        if not reg:
            flash('ยังไม่ผ่านวิชาบังคับก่อน', 'danger')
            return redirect(url_for('subject_detail', subject_id=subject.id))

    if subject.capacity != -1 and subject.current_enrolled >= subject.capacity:
        flash('จำนวนผู้ลงทะเบียนเต็มแล้ว', 'danger')
        return redirect(url_for('subject_detail', subject_id=subject.id))

    existing = Registration.query.filter_by(student_id_fk=student.id, subject_id_fk=subject.id).first()
    if existing:
        flash('คุณลงทะเบียนวิชานี้แล้ว', 'warning')
        return redirect(url_for('subject_detail', subject_id=subject.id))

    reg = Registration(student=student, subject=subject, grade=None)
    subject.current_enrolled += 1
    db.session.add(reg)
    db.session.commit()
    flash('ลงทะเบียนสำเร็จ', 'success')
    return redirect(url_for('student_profile'))

@app.route('/profile')
def student_profile():
    student = current_student()
    if not student or student.role != 'student':
        return redirect(url_for('login'))
    return render_template('student_profile.html', student=student)

# Admin Dashboard 
@app.route('/admin')
def admin_dashboard():
    if session.get('role') != 'admin':
        flash('คุณไม่มีสิทธิ์เข้าถึง', 'danger')
        return redirect(url_for('login'))
    registrations = Registration.query.all()
    return render_template('admin_dashboard.html', registrations=registrations)

@app.route('/admin/update_grade/<int:reg_id>', methods=['POST'])
def admin_update_grade(reg_id):
    if session.get('role') != 'admin':
        flash('คุณไม่มีสิทธิ์', 'danger')
        return redirect(url_for('login'))
    reg = Registration.query.get_or_404(reg_id)
    reg.grade = request.form.get('grade')
    db.session.commit()
    flash('อัปเดตเกรดเรียบร้อย', 'success')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
