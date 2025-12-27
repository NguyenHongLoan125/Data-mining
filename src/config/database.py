# from dotenv import load_dotenv
# load_dotenv()  # load biến môi trường từ .env

# import os
# from sqlalchemy import create_engine
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.orm import sessionmaker

# # ======================
# # 1. Đọc biến môi trường
# # ======================
# MYSQL_HOST = os.getenv("MYSQL_HOST")
# MYSQL_PORT = os.getenv("MYSQL_PORT")
# MYSQL_USER = os.getenv("MYSQL_USER")
# MYSQL_PASS = os.getenv("MYSQL_PASS")
# MYSQL_DB   = os.getenv("MYSQL_DB")

# # ======================
# # 2. Tạo DATABASE_URL
# # ======================
# DATABASE_URL = (
#     f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASS}"
#     f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
# )

# # ======================
# # 3. Tạo ENGINE kết nối DB
# # ======================
# # engine là đối tượng kết nối chính giữa Python và Database
# # pool_pre_ping=True giúp tránh lỗi MySQL timeout khi chạy lâu (crawler)

# engine = create_engine(
#     DATABASE_URL,
#     pool_pre_ping=True
# )

# # # ======================
# # # 4. Tạo SessionLocal
# # # ======================
# # # Session = phiên làm việc với database
# # # Dùng để: query, insert, update, delete, commit

# SessionLocal = sessionmaker(
#     autocommit=False,   # không tự commit
#     autoflush=False,    # không tự ghi khi chưa commit
#     bind=engine         # gắn session với engine
# )

# # ======================
# # 5. Base cho ORM Model
# # ======================
# # Tất cả model (Job, Company, Skill, ...) sẽ kế thừa từ Base

# Base = declarative_base()

# # ======================
# # 6. Hàm lấy DB session
# # ======================
# # Trả về session để làm việc với database
# # Dùng yield để đảm bảo session luôn được đóng sau khi dùng

# def get_db():
#     db = SessionLocal()     # mở session
#     try:
#         yield db            # trả session cho nơi gọi
#     finally:
#         db.close()          # đóng session (tránh leak connection)

# src/config/database.py
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import logging

logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Read database configuration
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASS = os.getenv("MYSQL_PASS", "")
MYSQL_DB = os.getenv("MYSQL_DB", "job_crawler_db")

# Create database URL
DATABASE_URL = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASS}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"

# Create engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False  # Set to True for SQL logging
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Create base class for ORM models
Base = declarative_base()


def get_db():
    """
    Dependency function to get database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# def test_connection():
#     """
#     Test database connection
#     """
#     try:
#         with engine.connect() as conn:
#             result = conn.execute("SELECT 1")
#             logger.info("✅ Database connection successful")
#             return True
#     except Exception as e:
#         logger.error(f"❌ Database connection failed: {e}")
#         return False


# # # Test connection on import
# # test_connection()