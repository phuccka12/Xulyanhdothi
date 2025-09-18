# file: backend/models.py

from sqlalchemy import Column, Integer, String, Enum as SQLAlchemyEnum, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from .database import Base
from pgvector.sqlalchemy import Vector
import enum
import datetime
from datetime import timezone

# ================= ENUMS =================
class UserRole(str, enum.Enum):
    admin = "admin"
    lecturer = "lecturer"
    student = "student"

class AttendanceStatus(str, enum.Enum):
    present = "present"
    absent = "absent"
    late = "late"

# ================= ASSOCIATION TABLE =================
# Bảng trung gian cho quan hệ nhiều-nhiều User (student) và Class
class Enrollment(Base):
    __tablename__ = "enrollments"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    class_id = Column(Integer, ForeignKey("classes.id"), nullable=False)

# ================= MODELS =================
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    user_code = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    password = Column(String, nullable=False)
    role = Column(SQLAlchemyEnum(UserRole), nullable=False)
    encoding = Column(Vector(128), nullable=True)

    # Quan hệ: Các lớp mà user này giảng dạy (nếu là giảng viên)
    # Sửa lại ở đây: Bỏ foreign_keys vì nó đã được định nghĩa rõ ở phía Class
    classes_taught = relationship("Class", back_populates="lecturer")
    
    # Quan hệ: Các lớp mà user này đã ghi danh (nếu là sinh viên)
    enrolled_classes = relationship("Class", secondary="enrollments", back_populates="students")

class Subject(Base):
    __tablename__ = "subjects"
    id = Column(Integer, primary_key=True, index=True)
    subject_code = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    classes = relationship("Class", back_populates="subject")

class Class(Base):
    __tablename__ = "classes"
    id = Column(Integer, primary_key=True, index=True)
    class_code = Column(String, unique=True, index=True, nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    lecturer_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Quan hệ: Giảng viên của lớp học này
    # Sửa lại ở đây: Chỉ định rõ foreign_keys
    lecturer = relationship("User", back_populates="classes_taught", foreign_keys=[lecturer_id])
    
    subject = relationship("Subject", back_populates="classes")
    students = relationship("User", secondary="enrollments", back_populates="enrolled_classes")

class AttendanceSession(Base):
    __tablename__ = "attendance_sessions"
    id = Column(Integer, primary_key=True, index=True)
    class_id = Column(Integer, ForeignKey("classes.id"), nullable=False)
    session_time = Column(DateTime, default=lambda: datetime.datetime.now(timezone.utc))
    is_active = Column(Boolean, default=True)
    class_info = relationship("Class")
    logs = relationship("AttendanceLog", back_populates="session")

class AttendanceLog(Base):
    __tablename__ = "attendance_logs"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("attendance_sessions.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(SQLAlchemyEnum(AttendanceStatus), nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.datetime.now(timezone.utc))
    student = relationship("User")
    session = relationship("AttendanceSession", back_populates="logs")