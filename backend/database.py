"""Database setup and SQLAlchemy ORM models."""

import os
from datetime import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Boolean, Text,
    DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import sessionmaker, relationship, declarative_base

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "grading.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()


# ── ORM Models ──────────────────────────────────────────────

class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    class_name = Column(String(100), nullable=False)
    date = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    questions = relationship("Question", back_populates="assignment",
                             cascade="all, delete-orphan", order_by="Question.order")
    students = relationship("Student", back_populates="assignment",
                            cascade="all, delete-orphan")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id"), nullable=False)
    title = Column(String(200), nullable=False)
    knowledge_point = Column(String(200), default="")
    max_score = Column(Integer, nullable=False)
    standard_answer = Column(Text, default="")
    solution_steps = Column(JSON, default=list)   # ["step1", "step2", ...]
    order = Column(Integer, default=0)

    assignment = relationship("Assignment", back_populates="questions")
    submissions = relationship("Submission", back_populates="question",
                               cascade="all, delete-orphan")


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id"), nullable=False)
    name = Column(String(100), nullable=False)

    assignment = relationship("Assignment", back_populates="students")
    submissions = relationship("Submission", back_populates="student",
                               cascade="all, delete-orphan")


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    raw_image = Column(String(500), default="")
    ocr_text = Column(Text, default="")

    # AI grading
    ai_score = Column(Float, nullable=True)
    ai_confidence = Column(String(20), default="uncertain")  # certain_correct / certain_wrong / uncertain
    ai_steps = Column(JSON, default=list)
    ai_note = Column(Text, default="")
    ai_suggested_tags = Column(JSON, default=list)

    # Teacher override
    teacher_score = Column(Float, nullable=True)
    teacher_confidence_override = Column(String(20), nullable=True)
    teacher_tags = Column(JSON, default=list)
    teacher_note = Column(Text, default="")
    teacher_reviewed = Column(Boolean, default=False)

    student = relationship("Student", back_populates="submissions")
    question = relationship("Question", back_populates="submissions")


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id"), nullable=False)
    name = Column(String(200), nullable=False)
    source = Column(String(20), default="base")   # base / ai_new
    use_count = Column(Integer, default=0)
    question_ids = Column(JSON, default=list)


# ── Helpers ─────────────────────────────────────────────────

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    Base.metadata.create_all(bind=engine)
