from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# Скрипт кайсы папкадан иштетилсе да, дайыма долбоордун негизги папкасындагы smartgate.db колдонулат
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_URL = "sqlite:///" + os.path.join(PROJECT_DIR, "smartgate.db").replace("\\", "/")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class AdminUser(Base):
    __tablename__ = "admins"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)

class Employee(Base):
    __tablename__ = "employees"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    role = Column(String)
    work_start_time = Column(String, default="09:00")
    work_end_time = Column(String, default="18:00")
    fine_per_minute = Column(Float, default=10.0)
    image_path = Column(String, nullable=True)
    is_in_office = Column(Boolean, default=False)  # Азыр офистеби?

class Log(Base):
    __tablename__ = "logs"
    id = Column(Integer, primary_key=True, index=True)
    user_name = Column(String, index=True)
    log_type = Column(String)  # CHECK_IN же CHECK_OUT
    timestamp = Column(DateTime, default=datetime.now)
    is_real = Column(Boolean, default=True)
    confidence = Column(Float, default=0.0)
    delay_minutes = Column(Integer, default=0)
    fine_amount = Column(Float, default=0.0)

Base.metadata.create_all(bind=engine)