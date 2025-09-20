# models.py
from datetime import date
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(8), unique=True, nullable=True)
    title = db.Column(db.String(10))
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    dob = db.Column(db.Date, nullable=True)
    school = db.Column(db.String(200))
    email = db.Column(db.String(200), unique=True, nullable=False)
    role = db.Column(db.String(20), default="student")
    password = db.Column(db.String(100), nullable=False)   # plain text password

    registrations = db.relationship('Registration', back_populates='student', cascade='all, delete-orphan')

    def check_password(self, password):
        return self.password == password

    def age(self):
        if not self.dob:
            return 0
        today = date.today()
        return today.year - self.dob.year - ((today.month, today.day) < (self.dob.month, self.dob.day))

class Subject(db.Model):
    __tablename__ = 'subjects'
    id = db.Column(db.Integer, primary_key=True)
    subject_code = db.Column(db.String(8), unique=True, nullable=False)
    name = db.Column(db.String(200), nullable=False)
    credits = db.Column(db.Integer, nullable=False)
    instructor = db.Column(db.String(200))
    prereq_code = db.Column(db.String(8), nullable=True)
    capacity = db.Column(db.Integer, nullable=False, default=-1)
    current_enrolled = db.Column(db.Integer, nullable=False, default=0)

    registrations = db.relationship('Registration', back_populates='subject', cascade='all, delete-orphan')

class Registration(db.Model):
    __tablename__ = 'registrations'
    id = db.Column(db.Integer, primary_key=True)
    student_id_fk = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    subject_id_fk = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    grade = db.Column(db.String(4), nullable=True)

    student = db.relationship('Student', back_populates='registrations')
    subject = db.relationship('Subject', back_populates='registrations')
