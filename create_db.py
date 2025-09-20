# create_db.py
from app import create_app
from models import db, Student, Subject, Registration
from datetime import date

app = create_app()
app.app_context().push()

db.drop_all()
db.create_all()

# นักเรียน 10 คน
for i in range(10):
    s = Student(
        student_id=f"69{100000+i}"[:8],
        title='นางสาว' if i%2==0 else 'นาย',
        first_name=f'Student{i+1}',
        last_name=f'Lastname{i+1}',
        dob=date(2007, (i%12)+1, (i%27)+1),
        school=f'School{i+1}',
        email=f'student{i+1}@example.com',
        role='student',
        password="password"
    )
    db.session.add(s)
db.session.commit()

# Admin
admin = Student(
    student_id=None,
    title='',
    first_name='Admin',
    last_name='User',
    dob=None,
    school='',
    email='admin@example.com',
    role='admin',
    password="admin123"
)
db.session.add(admin)
db.session.commit()

# รายวิชา
subjects = [
    ('05500001','Calculus I',3,'Dr. A',None,30),
    ('05500002','Calculus II',3,'Dr. A','05500001',25),
    ('05500003','Physics I',3,'Dr. B',None,30),
    ('90690001','Intro to Programming',4,'Dr. C',None,40),
    ('90690002','Data Structures',4,'Dr. C','90690001',30),
    ('90690003','English for Academic Purposes',2,'Dr. D',None,-1),
    ('05500004','Discrete Math',3,'Dr. E',None,20),
    ('90690004','Algorithms',3,'Dr. F','90690002',20),
    ('05500005','Chemistry',3,'Dr. G',None,25),
    ('90690005','Art Appreciation',2,'Dr. H',None,-1),
]
for code, name, cred, instr, prereq, cap in subjects:
    sub = Subject(subject_code=code, name=name, credits=cred, instructor=instr,
                  prereq_code=prereq, capacity=cap, current_enrolled=0)
    db.session.add(sub)
db.session.commit()

# ลงทะเบียนบางวิชา
all_students = Student.query.filter_by(role="student").all()
all_subjects = Subject.query.all()
for i, s in enumerate(all_students[:5]):
    subj = all_subjects[i]
    reg = Registration(student=s, subject=subj, grade=None)
    subj.current_enrolled += 1
    db.session.add(reg)
db.session.commit()

print("Database created with sample data.")
