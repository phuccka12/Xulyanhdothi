# file: backend/crud.py

from sqlalchemy.orm import Session
import bcrypt

from . import models, schemas

# ================= CRUD cho User =================
def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_user_by_code(db: Session, user_code: str):
    return db.query(models.User).filter(models.User.user_code == user_code).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt())
    db_user = models.User(
        email=user.email,
        user_code=user.user_code,
        name=user.name,
        password=hashed_password.decode('utf-8'),
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, user_id: int, user_update: schemas.UserUpdate):
    db_user = get_user(db, user_id=user_id)
    if not db_user:
        return None
    update_data = user_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_user, key, value)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int):
    db_user = get_user(db, user_id=user_id)
    if not db_user:
        return None
    db.delete(db_user)
    db.commit()
    return db_user

# HÀM BẠN ĐANG BỊ THIẾU
def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email=email)
    if not user:
        return False
    password_bytes = password.encode('utf-8')
    hashed_password_bytes = user.password.encode('utf-8')
    if not bcrypt.checkpw(password_bytes, hashed_password_bytes):
        return False
    return user


# ================= CRUD cho Subject =================
def get_subject_by_code(db: Session, subject_code: str):
    return db.query(models.Subject).filter(models.Subject.subject_code == subject_code).first()

def create_subject(db: Session, subject: schemas.SubjectCreate):
    db_subject = models.Subject(
        subject_code=subject.subject_code,
        name=subject.name
    )
    db.add(db_subject)
    db.commit()
    db.refresh(db_subject)
    return db_subject

# ================= CRUD cho Class =================
def get_class_by_code(db: Session, class_code: str):
    return db.query(models.Class).filter(models.Class.class_code == class_code).first()

def create_class(db: Session, class_create: schemas.ClassCreate):
    lecturer = get_user(db, user_id=class_create.lecturer_id)
    if not lecturer or lecturer.role != models.UserRole.lecturer:
        return None
    db_class = models.Class(
        class_code=class_create.class_code,
        subject_id=class_create.subject_id,
        lecturer_id=class_create.lecturer_id
    )
    db.add(db_class)
    db.commit()
    db.refresh(db_class)
    return db_class

# ================= CRUD cho Enrollment =================
def create_enrollment(db: Session, enrollment: schemas.EnrollmentCreate):
    student = get_user(db, user_id=enrollment.student_id)
    if not student or student.role != models.UserRole.student:
        return "student_not_valid"
    class_obj = db.query(models.Class).filter(models.Class.id == enrollment.class_id).first()
    if not class_obj:
        return "class_not_found"
    existing_enrollment = db.query(models.Enrollment).filter_by(
        student_id=enrollment.student_id,
        class_id=enrollment.class_id
    ).first()
    if existing_enrollment:
        return "already_enrolled"
    db_enrollment = models.Enrollment(
        student_id=enrollment.student_id,
        class_id=enrollment.class_id
    )
    db.add(db_enrollment)
    db.commit()
    db.refresh(db_enrollment)
    return db_enrollment

# ================= CRUD cho Attendance =================
def create_attendance_session(db: Session, class_id: int, lecturer_id: int):
    db_class = db.query(models.Class).filter(models.Class.id == class_id).first()
    if not db_class or db_class.lecturer_id != lecturer_id:
        return None
    db_session = models.AttendanceSession(class_id=class_id)
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session