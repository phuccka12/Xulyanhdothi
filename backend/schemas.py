# file: backend/schemas.py

from pydantic import BaseModel, ConfigDict, EmailStr
from .models import UserRole # Import enum UserRole từ models
from typing import Optional, List
import datetime
from .models import AttendanceStatus
# Schema cơ bản, chứa các trường chung
class UserBase(BaseModel):
    email: EmailStr 
    user_code: str
    name: str
    role: UserRole

# Schema dùng để tạo User, kế thừa từ UserBase và thêm password
class UserCreate(UserBase):
    password: str

# Schema dùng để đọc thông tin User (trả về từ API)
# Sẽ không chứa password để đảm bảo bảo mật
class User(UserBase):
    id: int

    # Cấu hình để Pydantic có thể đọc dữ liệu từ model của SQLAlchemy
    model_config = ConfigDict(from_attributes=True) 
# Schema mới cho việc đăng nhập
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Schema cho Token (JWT)
class Token(BaseModel):
    access_token: str
    token_type: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[UserRole] = None

# Schema cho môn học
class SubjectBase(BaseModel):
    subject_code: str
    name: str

class SubjectCreate(SubjectBase):
    pass

class Subject(SubjectBase):
    id: int
    model_config = ConfigDict(from_attributes=True) 

class ClassBase(BaseModel):
    class_code: str
    subject_id: int
    lecturer_id: int

class ClassCreate(ClassBase):
    pass

# Schema Class để trả về sẽ chứa thông tin chi tiết của subject và lecturer
class Class(ClassBase):
    id: int
    subject: Subject # Lồng schema Subject vào đây
    lecturer: User   # Lồng schema User vào đây

    model_config = ConfigDict(from_attributes=True)  
# Schema cho Enrollment
class EnrollmentBase(BaseModel):
    student_id: int
    class_id: int

class EnrollmentCreate(EnrollmentBase):
    pass

class Enrollment(EnrollmentBase):
    id: int
    model_config = ConfigDict(from_attributes=True) 
class ClassWithStudents(Class):
    students: List[User] = []  # Danh sách sinh viên trong lớp
    model_config = ConfigDict(from_attributes=True)
class UserWithClasses(User):
    enrolled_classes: List[Class] = []  # Danh sách lớp mà sinh viên đã đăng ký
    model_config = ConfigDict(from_attributes=True)
class AttendanceLogBase(BaseModel):
    student_id: int
    status: AttendanceStatus

class AttendanceLogCreate(AttendanceLogBase):
    session_id: int

class AttendanceLog(AttendanceLogBase):
    id: int
    timestamp: datetime.datetime
    student: User # Lồng thông tin sinh viên vào

    model_config = ConfigDict(from_attributes=True)

# Schema cho phiên điểm danh
class AttendanceSessionBase(BaseModel):
    class_id: int

class AttendanceSessionCreate(AttendanceSessionBase):
    pass

class AttendanceSession(AttendanceSessionBase):
    id: int
    session_time: datetime.datetime
    is_active: bool
    logs: List[AttendanceLog] = [] # Lồng danh sách điểm danh vào

    model_config = ConfigDict(from_attributes=True)