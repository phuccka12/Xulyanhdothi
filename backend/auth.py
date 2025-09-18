# file: backend/auth.py

import os
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
# THAY ĐỔI 1: Import HTTPBearer thay vì OAuth2PasswordBearer
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .models import UserRole
# Import các thành phần từ các file khác
from . import crud, models, schemas
from .database import get_db

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

# THAY ĐỔI 2: Sử dụng HTTPBearer() đơn giản hơn
oauth2_scheme = HTTPBearer()

# Hàm để tạo access token (giữ nguyên)
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# Hàm "Người Soát Vé"
# THAY ĐỔI 3: Tham số đầu vào bây giờ là `HTTPAuthorizationCredentials`
def get_current_user(token: HTTPAuthorizationCredentials = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Không thể xác thực thông tin",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # THAY ĐỔI 4: Lấy token từ `token.credentials`
        payload = jwt.decode(token.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = crud.get_user_by_email(db, email=email)
    if user is None:
        raise credentials_exception
    
    return user

# Hàm này sẽ kiểm tra xem user hiện tại có phải là admin không
def get_current_admin_user(current_user: models.User = Depends(get_current_user)):
    # In ra thông tin vai trò của user hiện tại để debug
    print(f"DEBUG: Checking user role. User Role is: '{current_user.role}', Type is: {type(current_user.role)}")
    # Bây giờ chúng ta chỉ cần kiểm tra vai trò của user đó
    if current_user.role != UserRole.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, # 403 Forbidden
            detail="Không có quyền truy cập, yêu cầu vai trò Admin"
        )

    # Nếu đúng là admin, trả về thông tin user
    return current_user 

# Kiểm tra phiên đăng nhập của giảng viên , xem có phải là giảng viên hay không
def get_current_lecturer_user(current_user: models.User = Depends(get_current_user)):
    if current_user.role != UserRole.lecturer:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Không có quyền truy cập, yêu cầu vai trò Giảng viên"
        )
    return current_user
