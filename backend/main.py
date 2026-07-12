"""FastAPI application — all routes for the grading system."""

import os
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
import threading

from database import get_db, init_db, SessionLocal
from schemas import (
    AssignmentCreate, AssignmentOut, QuestionCreate, QuestionOut,
    StudentCreate, StudentOut, SubmissionOut, TeacherReview,
    CommentRequest, CommentOut, QuestionAnalytics, TagOut, TagUpdate, TagMerge,
)
from grading.engine import GradingEngine
from grading.llm import LLMClient

app = FastAPI(title="希沃智教π · 智能批改系统", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

llm = LLMClient()
engine = GradingEngine(llm)

# Thread-safe grading progress tracker
_grading_progress = {}
_progress_lock = threading.Lock()


@app.on_event("startup")
def on_startup():
    init_db()


# ════════════════════════════════════════════════════════════
# Assignments
# ════════════════════════════════════════════════════════════

@app.get("/api/assignments", response_model=list[AssignmentOut])
def list_assignments(db: Session = Depends(get_db)):
    rows = db.query(
        __import__('database', fromlist=['Assignment']).Assignment,
        func.count(func.distinct(
            __import__('database', fromlist=['Question']).Question.id
        )).label("question_count"),
    ).outerjoin(
        __import__('database', fromlist=['Question']).Question
    ).group_by(
        __import__('database', fromlist=['Assignment']).Assignment.id
    ).all()

    from database import Assignment, Question, Student
    assignments = db.query(Assignment).all()
    result = []
    for a in assignments:
        qc = db.query(Question).filter(Question.assignment_id == a.id).count()
        sc = db.query(Student).filter(Student.assignment_id == a.id).count()
        out = AssignmentOut(
            id=a.id, title=a.title, class_name=a.class_name,
            date=a.date, created_at=a.created_at,
            question_count=qc, student_count=sc,
        )
        result.append(out)
    return result


@app.get("/api/assignments/{aid}", response_model=AssignmentOut)
def get_assignment(aid: int, db: Session = Depends(get_db)):
    from database import Assignment, Question, Student
    a = db.query(Assignment).get(aid)
    if not a:
        raise HTTPException(404, "Assignment not found")
    qc = db.query(Question).filter(Question.assignment_id == aid).count()
    sc = db.query(Student).filter(Student.assignment_id == aid).count()
    return AssignmentOut(
        id=a.id, title=a.title, class_name=a.class_name,
        date=a.date, created_at=a.created_at,
        question_count=qc, student_count=sc,
    )


# ════════════════════════════════════════════════════════════
# Questions
# ════════════════════════════════════════════════════════════

@app.get("/api/assignments/{aid}/questions", response_model=list[QuestionOut])
def list_questions(aid: int, db: Session = Depends(get_db)):
    from database import Question
    qs = db.query(Question).filter(Question.assignment_id == aid).order_by(Question.order).all()
    return qs


@app.post("/api/assignments/{aid}/questions", response_model=QuestionOut)
def create_question(aid: int, body: QuestionCreate, db: Session = Depends(get_db)):
    from database import Question, Assignment
    if not db.query(Assignment).get(aid):
        raise HTTPException(404, "Assignment not found")
    max_order = db.query(func.max(Question.order)).filter(Question.assignment_id == aid).scalar() or 0
    q = Question(assignment_id=aid, order=max_order + 1, **body.model_dump())
    db.add(q)
    db.commit()
    db.refresh(q)
    return q


# ════════════════════════════════════════════════════════════
# Students
# ════════════════════════════════════════════════════════════

@app.get("/api/assignments/{aid}/students", response_model=list[StudentOut])
def list_students(aid: int, db: Session = Depends(get_db)):
    from database import Student
    return db.query(Student).filter(Student.assignment_id == aid).all()


@app.post("/api/assignments/{aid}/students", response_model=StudentOut)
def create_student(aid: int, body: StudentCreate, db: Session = Depends(get_db)):
    from database import Student, Assignment
    if not db.query(Assignment).get(aid):
        raise HTTPException(404, "Assignment not found")
    s = Student(assignment_id=aid, name=body.name)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


# ════════════════════════════════════════════════════════════
# Submissions & Grading
# ════════════════════════════════════════════════════════════

@app.get("/api/assignments/{aid}/submissions", response_model=list[SubmissionOut])
def list_submissions(aid: int, student_id: Optional[int] = None, db: Session = Depends(get_db)):
    from database import Submission, Student
    q = db.query(Submission).join(Student).filter(Student.assignment_id == aid)
    if student_id:
        q = q.filter(Submission.student_id == student_id)
    return q.all()


@app.get("/api/submissions/{sid}", response_model=SubmissionOut)
def get_submission(sid: int, db: Session = Depends(get_db)):
    from database import Submission
    sub = db.query(Submission).get(sid)
    if not sub:
        raise HTTPException(404, "Submission not found")
    return sub


@app.post("/api/assignments/{aid}/grade")
async def grade_assignment(aid: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Kick off AI grading as a background task. Returns immediately with job status."""
    from database import Assignment, Question, Student, Submission

    assignment = db.query(Assignment).get(aid)
    if not assignment:
        raise HTTPException(404, "Assignment not found")

    with _progress_lock:
        if _grading_progress.get(aid, {}).get("active"):
            raise HTTPException(409, "Grading already in progress")

    questions = db.query(Question).filter(Question.assignment_id == aid).order_by(Question.order).all()
    students = db.query(Student).filter(Student.assignment_id == aid).all()

    if not questions or not students:
        raise HTTPException(400, "Need questions and students before grading")

    # Count how many submissions actually need grading
    need_grading = 0
    for student in students:
        for question in questions:
            sub = db.query(Submission).filter(
                Submission.student_id == student.id,
                Submission.question_id == question.id,
            ).first()
            if sub and sub.teacher_reviewed:
                continue
            if sub and sub.ai_score is not None and sub.ai_confidence != "uncertain":
                continue
            need_grading += 1

    total = len(students) * len(questions)
    with _progress_lock:
        _grading_progress[aid] = {"completed": 0, "total": need_grading, "active": True, "errors": 0, "llm_calls": 0, "skipped": 0}

    background_tasks.add_task(_run_grading, aid, students, questions)
    return {"status": "started", "total": total, "need_grading": need_grading}


async def _run_grading(aid: int, students, questions):
    """Background task: grade all submissions with progress tracking."""
    from database import Submission

    db = SessionLocal()
    try:
        for student in students:
            for question in questions:
                sub = db.query(Submission).filter(
                    Submission.student_id == student.id,
                    Submission.question_id == question.id,
                ).first()

                if not sub:
                    sub = Submission(student_id=student.id, question_id=question.id)
                    db.add(sub)
                    db.flush()

                if sub.teacher_reviewed:
                    with _progress_lock:
                        _grading_progress[aid]["completed"] += 1
                        _grading_progress[aid]["skipped"] += 1
                    continue
                if sub.ai_score is not None and sub.ai_confidence != "uncertain":
                    with _progress_lock:
                        _grading_progress[aid]["completed"] += 1
                        _grading_progress[aid]["skipped"] += 1
                    continue

                student_text = sub.ocr_text or ""
                if not student_text.strip():
                    sub.ai_score = None
                    sub.ai_confidence = "uncertain"
                    sub.ai_note = "未检测到学生作答内容，请教师手动审阅。"
                    sub.ai_steps = []
                    sub.ai_suggested_tags = []
                    db.commit()
                    with _progress_lock:
                        _grading_progress[aid]["completed"] += 1
                    continue

                try:
                    result = await engine.grade(
                        question_title=question.title,
                        standard_answer=question.standard_answer,
                        solution_steps=question.solution_steps or [],
                        student_text=student_text,
                        max_score=question.max_score,
                    )
                    sub.ai_score = result["score"]
                    sub.ai_confidence = result["confidence"]
                    sub.ai_steps = result["steps"]
                    sub.ai_note = result["note"]
                    sub.ai_suggested_tags = result["suggested_tags"]
                    db.commit()
                    with _progress_lock:
                        _grading_progress[aid]["completed"] += 1
                        if not result.get("_exact_match"):
                            _grading_progress[aid]["llm_calls"] += 1
                except Exception as e:
                    sub.ai_confidence = "uncertain"
                    sub.ai_note = f"AI批改异常：{e}"
                    db.commit()
                    with _progress_lock:
                        _grading_progress[aid]["completed"] += 1
                        _grading_progress[aid]["errors"] += 1
    finally:
        with _progress_lock:
            _grading_progress[aid]["active"] = False
        db.close()


@app.get("/api/assignments/{aid}/grading-progress")
def grading_progress(aid: int):
    """Poll grading progress. Frontend calls this every 500ms during grading."""
    with _progress_lock:
        p = _grading_progress.get(aid, {"completed": 0, "total": 0, "active": False, "errors": 0, "llm_calls": 0, "skipped": 0})
    return p


@app.post("/api/assignments/{aid}/reset")
def reset_assignment(aid: int, db: Session = Depends(get_db)):
    """Reset all grading data for this assignment back to initial state."""
    from database import Submission, Tag

    # Reset all submissions: clear AI and teacher grading data
    subs = db.query(Submission).join(
        __import__('database', fromlist=['Student']).Student
    ).filter(
        __import__('database', fromlist=['Student']).Student.assignment_id == aid
    ).all()

    for sub in subs:
        sub.ai_score = None
        sub.ai_confidence = "uncertain"
        sub.ai_steps = []
        sub.ai_note = ""
        sub.ai_suggested_tags = []
        sub.teacher_score = None
        sub.teacher_confidence_override = None
        sub.teacher_tags = []
        sub.teacher_note = ""
        sub.teacher_reviewed = False

    # Reset tags: delete AI-generated tags, reset use_count for base tags
    db.query(Tag).filter(Tag.assignment_id == aid, Tag.source == "ai_new").delete()
    db.query(Tag).filter(Tag.assignment_id == aid).update({"use_count": 0}, synchronize_session=False)

    # Clear grading progress
    with _progress_lock:
        _grading_progress.pop(aid, None)

    db.commit()
    return {"ok": True, "submissions_reset": len(subs)}


@app.post("/api/submissions/{sid}/review", response_model=SubmissionOut)
def review_submission(sid: int, body: TeacherReview, db: Session = Depends(get_db)):
    """Teacher reviews/overrides an AI grading result."""
    from database import Submission
    sub = db.query(Submission).get(sid)
    if not sub:
        raise HTTPException(404, "Submission not found")

    sub.teacher_score = body.score
    sub.teacher_confidence_override = body.confidence_override
    sub.teacher_tags = body.tags
    sub.teacher_note = body.note
    sub.teacher_reviewed = True
    db.commit()
    db.refresh(sub)
    return sub


# ════════════════════════════════════════════════════════════
# Comments
# ════════════════════════════════════════════════════════════

@app.post("/api/assignments/{aid}/comments", response_model=CommentOut)
def generate_comment(aid: int, body: CommentRequest, db: Session = Depends(get_db)):
    """Generate a comment draft for a student based on confirmed grading results."""
    from database import Assignment, Question, Student, Submission

    student = db.query(Student).get(body.student_id)
    if not student or student.assignment_id != aid:
        raise HTTPException(404, "Student not found")

    questions = db.query(Question).filter(Question.assignment_id == aid).order_by(Question.order).all()
    submissions = db.query(Submission).filter(Submission.student_id == body.student_id).all()
    sub_map = {s.question_id: s for s in submissions}

    total = 0
    max_total = 0
    low_qs = []
    uncertain_qs = []

    for q in questions:
        s = sub_map.get(q.id)
        max_total += q.max_score
        if not s:
            continue
        score = s.teacher_score if s.teacher_score is not None else s.ai_score
        conf = s.teacher_confidence_override or s.ai_confidence
        if conf == "uncertain" and s.teacher_score is None:
            uncertain_qs.append(q)
        else:
            total += (score or 0)
            if score is not None and score < q.max_score * 0.5:
                note = s.teacher_note or s.ai_note or ""
                tags = s.teacher_tags or []
                tag_str = "；".join(tags) if tags else note
                low_qs.append(f"第{q.order}题（{q.title}，{int(score)}/{q.max_score}分）：{tag_str}")

    pct = round(total / max_total * 100) if max_total > 0 else 0
    name = student.name

    parts = []
    if pct >= 85:
        parts.append(f"{name}同学本次作业整体表现优秀，基础扎实。")
    elif pct >= 65:
        parts.append(f"{name}同学本次作业表现中等，部分基础知识点仍需巩固。")
    else:
        parts.append(f"{name}同学本次作业暴露出较多基础薄弱点，需要重点跟进。")

    if low_qs:
        parts.append(f"主要问题集中在：{'；'.join(low_qs)}。")
    if uncertain_qs:
        qnums = "、".join(str(q.order) for q in uncertain_qs)
        parts.append(f"此外，第{qnums}题的作答过程需要当面确认。")

    parts.append(f"总得分：{int(total)}/{max_total}（{pct}%）。建议针对薄弱知识点进行专项练习。")
    draft = "\n\n".join(parts)

    return CommentOut(draft=draft)


# ════════════════════════════════════════════════════════════
# Lesson Prep Analytics
# ════════════════════════════════════════════════════════════

@app.get("/api/assignments/{aid}/prep", response_model=list[QuestionAnalytics])
def prep_analytics(aid: int, db: Session = Depends(get_db)):
    """Aggregate grading results per question for lesson prep."""
    from database import Question, Student, Submission

    questions = db.query(Question).filter(Question.assignment_id == aid).order_by(Question.order).all()
    students = db.query(Student).filter(Student.assignment_id == aid).all()

    result = []
    for q in questions:
        scores = []
        low_students = []
        tag_counts = {}

        for st in students:
            sub = db.query(Submission).filter(
                Submission.student_id == st.id,
                Submission.question_id == q.id,
            ).first()
            if not sub:
                continue
            score = sub.teacher_score if sub.teacher_score is not None else sub.ai_score
            conf = sub.teacher_confidence_override or sub.ai_confidence
            if conf == "uncertain" and sub.teacher_score is None:
                continue
            s = score or 0
            scores.append(s)
            if s < q.max_score * 0.6:
                low_students.append(f"{st.name}({int(s)}分)")

            # Aggregate tags
            tags = sub.teacher_tags or sub.ai_suggested_tags or []
            for tag in tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1

        avg = sum(scores) / len(scores) if scores else 0
        avg_pct = round(avg / q.max_score * 100) if q.max_score > 0 else 0

        error_tags = [
            {"tag": t, "count": c}
            for t, c in sorted(tag_counts.items(), key=lambda x: -x[1])
        ]

        result.append(QuestionAnalytics(
            question_id=q.id, title=q.title, knowledge_point=q.knowledge_point,
            max_score=q.max_score, avg_score=round(avg, 1), avg_pct=avg_pct,
            low_students=low_students, error_tags=error_tags,
        ))

    result.sort(key=lambda x: x.avg_pct)
    return result


# ════════════════════════════════════════════════════════════
# Tags
# ════════════════════════════════════════════════════════════

@app.get("/api/assignments/{aid}/tags", response_model=list[TagOut])
def list_tags(aid: int, db: Session = Depends(get_db)):
    from database import Tag
    tags = db.query(Tag).filter(Tag.assignment_id == aid).order_by(Tag.use_count.desc()).all()
    return tags


@app.post("/api/assignments/{aid}/tags", response_model=TagOut)
def create_tag(aid: int, name: str, source: str = "base", db: Session = Depends(get_db)):
    from database import Tag
    existing = db.query(Tag).filter(Tag.assignment_id == aid, Tag.name == name).first()
    if existing:
        return existing
    t = Tag(assignment_id=aid, name=name, source=source)
    db.add(t)
    db.commit()
    db.refresh(t)
    return t


@app.put("/api/tags/{tid}", response_model=TagOut)
def update_tag(tid: int, body: TagUpdate, db: Session = Depends(get_db)):
    from database import Tag
    tag = db.query(Tag).get(tid)
    if not tag:
        raise HTTPException(404, "Tag not found")
    if body.name is not None:
        tag.name = body.name
    db.commit()
    db.refresh(tag)
    return tag


@app.post("/api/tags/merge", response_model=TagOut)
def merge_tags(body: TagMerge, db: Session = Depends(get_db)):
    from database import Tag, Submission
    keep = db.query(Tag).get(body.keep_id)
    if not keep:
        raise HTTPException(404, "Keep tag not found")

    for mid in body.merge_ids:
        if mid == body.keep_id:
            continue
        merge_tag = db.query(Tag).get(mid)
        if not merge_tag:
            continue
        # Accumulate count
        keep.use_count += merge_tag.use_count
        # Merge question_ids
        qids = list(set((keep.question_ids or []) + (merge_tag.question_ids or [])))
        keep.question_ids = qids
        # Update submissions referencing the merged tag
        subs = db.query(Submission).all()
        for sub in subs:
            if merge_tag.name in (sub.teacher_tags or []):
                sub.teacher_tags = [keep.name if t == merge_tag.name else t for t in sub.teacher_tags]
        db.delete(merge_tag)

    db.commit()
    db.refresh(keep)
    return keep


@app.delete("/api/tags/{tid}")
def delete_tag(tid: int, db: Session = Depends(get_db)):
    from database import Tag
    tag = db.query(Tag).get(tid)
    if not tag:
        raise HTTPException(404, "Tag not found")
    db.delete(tag)
    db.commit()
    return {"ok": True}


# ════════════════════════════════════════════════════════════
# Report (class-level analytics)
# ════════════════════════════════════════════════════════════

@app.get("/api/assignments/{aid}/report")
def class_report(aid: int, db: Session = Depends(get_db)):
    """Full class report: per-question stats, per-student scores, top error patterns."""
    from database import Question, Student, Submission, Tag

    questions = db.query(Question).filter(Question.assignment_id == aid).order_by(Question.order).all()
    students = db.query(Student).filter(Student.assignment_id == aid).all()

    # Per-question
    q_stats = []
    for q in questions:
        scores = []
        uncertain = 0
        for st in students:
            sub = db.query(Submission).filter(
                Submission.student_id == st.id, Submission.question_id == q.id
            ).first()
            if not sub:
                continue
            conf = sub.teacher_confidence_override or sub.ai_confidence
            if conf == "uncertain" and sub.teacher_score is None:
                uncertain += 1
                continue
            scores.append(sub.teacher_score if sub.teacher_score is not None else (sub.ai_score or 0))
        avg = sum(scores) / len(scores) if scores else 0
        q_stats.append({
            "question_id": q.id, "title": q.title, "max_score": q.max_score,
            "avg_pct": round(avg / q.max_score * 100) if q.max_score else 0,
            "uncertain": uncertain,
        })

    # Per-student
    s_stats = []
    for st in students:
        total = 0
        mx = 0
        unc = 0
        for q in questions:
            mx += q.max_score
            sub = db.query(Submission).filter(
                Submission.student_id == st.id, Submission.question_id == q.id
            ).first()
            if not sub:
                continue
            conf = sub.teacher_confidence_override or sub.ai_confidence
            if conf == "uncertain" and sub.teacher_score is None:
                unc += 1
            else:
                total += (sub.teacher_score if sub.teacher_score is not None else (sub.ai_score or 0))
        s_stats.append({
            "student_id": st.id, "name": st.name,
            "total": int(total), "max": mx,
            "pct": round(total / mx * 100) if mx else 0,
            "uncertain": unc,
        })

    # Top error tags
    tags = db.query(Tag).filter(Tag.assignment_id == aid).order_by(Tag.use_count.desc()).limit(10).all()
    top_tags = [{"name": t.name, "count": t.use_count, "source": t.source} for t in tags]

    class_avg = sum(s["total"] for s in s_stats) / sum(s["max"] for s in s_stats) * 100 if s_stats else 0

    return {
        "class_avg_pct": round(class_avg),
        "student_count": len(students),
        "question_stats": q_stats,
        "student_stats": s_stats,
        "top_error_tags": top_tags,
    }
