# file: backend/main.py

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
# Import các thành phần đã tạo
from . import models, schemas, crud, auth
from .database import engine, get_db

# Tạo bảng trong CSDL
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Hệ Thống Điểm Danh", version="1.0.0")

# Cấu hình CORS
origins = ["http://localhost:5173", "http://localhost:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Endpoint gốc
@app.get("/")
def read_root():
    return {"message": "Chào mừng đến với API Điểm Danh!"}

# API Endpoint để tạo người dùng mới
@app.post("/users/", response_model=schemas.User, tags=["Users"])
def create_new_user(
    user: schemas.UserCreate, 
    db: Session = Depends(get_db), 
    # <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
    # DÒNG NÀY BỊ THIẾU: NÓ BẮT BUỘC PHẢI CÓ "NGƯỜI SOÁT VÉ VIP"
    admin_user: models.User = Depends(auth.get_current_admin_user)
    # <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
):
    # Kiểm tra xem email hoặc user_code đã tồn tại chưa
    db_user_by_email = crud.get_user_by_email(db, email=user.email)
    if db_user_by_email:
        raise HTTPException(status_code=400, detail="Email đã tồn tại")
    
    db_user_by_code = crud.get_user_by_code(db, user_code=user.user_code)
    if db_user_by_code:
        raise HTTPException(status_code=400, detail="User code đã tồn tại")
    
    return crud.create_user(db=db, user=user)

# API Endpoint để đăng nhập
@app.post("/login", response_model=schemas.Token, tags=["Authentication"])
def login(form_data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, email=form_data.email, password=form_data.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Email hoặc mật khẩu không chính xác",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = auth.create_access_token(
        data={"sub": user.email}
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

# API Endpoint mới để lấy thông tin của user đang đăng nhập
@app.get("/users/me", response_model=schemas.User, tags=["Users"])
def read_users_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user 

# API Endpoint để lấy danh sách người dùng (chỉ admin mới được phép)
@app.get("/users/", response_model=List[schemas.User], tags=["Users"])
def read_users(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db), 
    admin_user: models.User = Depends(auth.get_current_admin_user)
):
    users = crud.get_users(db, skip=skip, limit=limit)
    return users 
# API Endpoint để lấy thông tin chi tiết một người dùng bằng ID
@app.get("/users/{user_id}", response_model=schemas.User, tags=["Users"])
def read_user(
    user_id: int, 
    db: Session = Depends(get_db), 
    admin_user: models.User = Depends(auth.get_current_admin_user)
):
    """
    Lấy thông tin của một người dùng cụ thể bằng ID. Yêu cầu quyền Admin.
    """
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        # Nếu không tìm thấy user, trả về lỗi 404 Not Found
        raise HTTPException(status_code=404, detail="User not found")
    return db_user 

# API Endpoint để cập nhật thông tin user
@app.put("/users/{user_id}", response_model=schemas.User, tags=["Users"])
def update_user_info(
    user_id: int, 
    user_update: schemas.UserUpdate,
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(auth.get_current_admin_user)
):
    """
    Update a user's information. Requires Admin role.
    You can update one or more fields: `name`, `role`.
    """
    updated_user = crud.update_user(db, user_id=user_id, user_update=user_update)
    if updated_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user 

# API Endpoint để xóa user
@app.delete("/users/{user_id}", response_model=schemas.User, tags=["Users"])
def delete_user_by_id(
    user_id: int,
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(auth.get_current_admin_user)
):
    """
    Xóa một người dùng bằng ID. Yêu cầu quyền Admin.
    """
    deleted_user = crud.delete_user(db, user_id=user_id)
    if deleted_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return deleted_user

# API Endpoint để tạo môn học mới
@app.post("/subjects/", response_model=schemas.Subject, tags=["Subjects"])
def create_new_subject(
    subject: schemas.SubjectCreate,
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(auth.get_current_admin_user)
):
    """
    Tạo một môn học mới. Yêu cầu quyền Admin.
    """
    db_subject = crud.get_subject_by_code(db, subject_code=subject.subject_code)
    if db_subject:
        raise HTTPException(status_code=400, detail="Mã môn học đã tồn tại")
    return crud.create_subject(db=db, subject=subject) 

@app.post("/classes/", response_model=schemas.Class, tags=["Classes"])
def create_new_class(
    class_create: schemas.ClassCreate,
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(auth.get_current_admin_user)
):
    """
    Tạo một lớp học mới từ một môn học và một giảng viên. Yêu cầu quyền Admin.
    """
    if crud.get_class_by_code(db, class_code=class_create.class_code):
        raise HTTPException(status_code=400, detail="Mã lớp học đã tồn tại")
# Kiểm tra xem môn học có tồn tại không
    created_class = crud.create_class(db, class_create=class_create)
    if not created_class:
        raise HTTPException(status_code=400, detail="ID giảng viên không hợp lệ hoặc không phải là giảng viên")

    return created_class 

# API Endpoint để ghi danh sinh viên vào lớp học
@app.post("/enrollments/", response_model=schemas.Enrollment, tags=["Enrollments"])
def enroll_student_in_class(
    enrollment: schemas.EnrollmentCreate,
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(auth.get_current_admin_user)
):
    """
    Ghi danh một sinh viên vào một lớp học. Yêu cầu quyền Admin.
    """
    result = crud.create_enrollment(db, enrollment=enrollment)

    if result == "student_not_valid":
        raise HTTPException(status_code=400, detail="ID sinh viên không hợp lệ hoặc không phải là sinh viên")
    if result == "class_not_found":
        raise HTTPException(status_code=404, detail="Không tìm thấy lớp học")
    if result == "already_enrolled":
        raise HTTPException(status_code=400, detail="Sinh viên đã được ghi danh vào lớp này từ trước")

    return result
#API Endpoint phiên điểm danh 
@app.post("/attendance/start", response_model=schemas.AttendanceSession, tags=["Attendance"])
def start_attendance_session(
    session_create: schemas.AttendanceSessionCreate,
    db: Session = Depends(get_db),
    current_lecturer: models.User = Depends(auth.get_current_lecturer_user)
):
    """
    Bắt đầu một phiên điểm danh mới cho một lớp học. 
    Yêu cầu quyền Giảng viên và Giảng viên đó phải phụ trách lớp học này.
    """
    # lecturer_id được lấy từ token của người đang đăng nhập
    lecturer_id = current_lecturer.id

    new_session = crud.create_attendance_session(db, class_id=session_create.class_id, lecturer_id=lecturer_id)

    if not new_session:
        raise HTTPException(
            status_code=403, 
            detail="Không thể bắt đầu phiên điểm danh: Lớp học không tồn tại hoặc bạn không phải là giảng viên của lớp này."
        )

    return new_session