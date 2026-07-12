"""Pydantic schemas for API request/response validation."""

from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ── Assignment ──────────────────────────────────────────────

class AssignmentBase(BaseModel):
    title: str
    class_name: str
    date: str

class AssignmentCreate(AssignmentBase):
    pass

class AssignmentOut(AssignmentBase):
    id: int
    created_at: datetime
    question_count: int = 0
    student_count: int = 0
    class Config:
        from_attributes = True


# ── Question ────────────────────────────────────────────────

class QuestionBase(BaseModel):
    title: str
    knowledge_point: str = ""
    max_score: int
    standard_answer: str = ""
    solution_steps: list[str] = Field(default_factory=list)

class QuestionCreate(QuestionBase):
    pass

class QuestionOut(QuestionBase):
    id: int
    assignment_id: int
    order: int
    class Config:
        from_attributes = True


# ── Student ─────────────────────────────────────────────────

class StudentBase(BaseModel):
    name: str

class StudentCreate(StudentBase):
    pass

class StudentOut(StudentBase):
    id: int
    assignment_id: int
    class Config:
        from_attributes = True


# ── Submission / Grading ────────────────────────────────────

class StepEval(BaseModel):
    text: str
    correct: bool
    note: str = ""
    confidence: str = "certain"

class GradingResult(BaseModel):
    score: Optional[float] = None
    confidence: str = "uncertain"
    steps: list[StepEval] = Field(default_factory=list)
    note: str = ""
    suggested_tags: list[str] = Field(default_factory=list)

class SubmissionOut(BaseModel):
    id: int
    student_id: int
    question_id: int
    ocr_text: str = ""
    raw_image: str = ""

    ai_score: Optional[float] = None
    ai_confidence: str = "uncertain"
    ai_steps: list = Field(default_factory=list)
    ai_note: str = ""
    ai_suggested_tags: list = Field(default_factory=list)

    teacher_score: Optional[float] = None
    teacher_confidence_override: Optional[str] = None
    teacher_tags: list = Field(default_factory=list)
    teacher_note: str = ""
    teacher_reviewed: bool = False
    class Config:
        from_attributes = True

class TeacherReview(BaseModel):
    score: Optional[float] = None
    confidence_override: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    note: str = ""


# ── Comment ─────────────────────────────────────────────────

class CommentRequest(BaseModel):
    student_id: int

class CommentOut(BaseModel):
    draft: str


# ── Analytics ───────────────────────────────────────────────

class QuestionAnalytics(BaseModel):
    question_id: int
    title: str
    knowledge_point: str
    max_score: int
    avg_score: float
    avg_pct: int
    low_students: list[str] = Field(default_factory=list)
    error_tags: list[dict] = Field(default_factory=list)


# ── Tag ─────────────────────────────────────────────────────

class TagOut(BaseModel):
    id: int
    name: str
    source: str
    use_count: int
    question_ids: list = Field(default_factory=list)
    class Config:
        from_attributes = True

class TagUpdate(BaseModel):
    name: Optional[str] = None

class TagMerge(BaseModel):
    keep_id: int
    merge_ids: list[int]
