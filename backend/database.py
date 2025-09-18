# file: backend/database.py

import os
from sqlalchemy import create_engine
# Import lại declarative_base để tạo ra Base
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# Thêm statement_cache_size=0 để tránh lỗi "DuplicatePreparedStatement"
engine = create_engine(DATABASE_URL, connect_args={"options": "-c statement_cache_size=0"})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base được tạo ra ở đây
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()