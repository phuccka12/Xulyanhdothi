# file: backend/create_admin.py

import bcrypt
from .database import SessionLocal
from .models import User, UserRole

# --- HÃY THAY ĐỔI THÔNG TIN ADMIN MỚI Ở ĐÂY ---
NEW_ADMIN_EMAIL = "admin@gmail.com"
NEW_ADMIN_PASSWORD = "@2331540046"
NEW_ADMIN_USER_CODE = "ADMIN001"
NEW_ADMIN_NAME = "PhucAdmin"
# ----------------------------------------------

def create_super_admin():
    print("Bắt đầu quá trình tạo admin...")
    # Tạo một session database
    db = SessionLocal()
    
    try:
        # Kiểm tra xem admin đã tồn tại chưa
        existing_admin = db.query(User).filter(User.email == NEW_ADMIN_EMAIL).first()
        if existing_admin:
            print(f"(!) Admin với email '{NEW_ADMIN_EMAIL}' đã tồn tại. Bỏ qua.")
            return

        # Băm mật khẩu
        hashed_password = bcrypt.hashpw(NEW_ADMIN_PASSWORD.encode('utf-8'), bcrypt.gensalt())

        # Tạo đối tượng user admin mới
        new_admin = User(
            email=NEW_ADMIN_EMAIL,
            password=hashed_password.decode('utf-8'),
            user_code=NEW_ADMIN_USER_CODE,
            name=NEW_ADMIN_NAME,
            role=UserRole.admin
        )

        # Thêm vào database
        db.add(new_admin)
        db.commit()
        
        print(f"✅ Tạo tài khoản admin '{NEW_ADMIN_EMAIL}' thành công!")

    finally:
        # Luôn đóng session sau khi hoàn thành
        db.close()
        print("Đã đóng kết nối database.")

# Chạy hàm chính khi file được thực thi
if __name__ == "__main__":
    create_super_admin()