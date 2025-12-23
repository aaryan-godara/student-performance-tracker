"""
FastAPI application main file
Student Performance Tracker API
"""
from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import timedelta
from app import models, schemas, crud
from app.database import get_db, init_db
from app.auth import (
    Token, UserCreate, UserLogin, User,
    authenticate_user, create_access_token, create_user,
    get_current_user, get_current_user_required, require_role,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

# Initialize database tables
init_db()

# Create FastAPI app
app = FastAPI(
    title="Student Performance Tracker API",
    description="RESTful API for tracking and analyzing student academic performance with JWT authentication",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS for dashboard integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Root"])
def read_root():
    """Root endpoint with API information"""
    return {
        "message": "Student Performance Tracker API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "students": "/students/",
            "subjects": "/subjects/",
            "grades": "/grades/",
            "analytics": "/analytics/"
        }
    }


@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    """Check if API and database are healthy"""
    try:
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database connection failed: {str(e)}"
        )


# ==================== AUTHENTICATION ENDPOINTS ====================

@app.post("/auth/login", response_model=Token, tags=["Authentication"])
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Login to get JWT access token
    
    Default users:
    - admin / admin123 (admin role)
    - faculty / faculty123 (faculty role)
    """
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"], "role": user["role"]},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/auth/register", response_model=User, tags=["Authentication"])
def register(user_data: UserCreate, current_user: dict = Depends(require_role(["admin"]))):
    """Register a new user (admin only)"""
    user = create_user(user_data.username, user_data.password, user_data.role)
    return User(
        id=user["id"],
        username=user["username"],
        role=user["role"],
        is_active=user["is_active"]
    )


@app.get("/auth/me", response_model=User, tags=["Authentication"])
def get_me(current_user: dict = Depends(get_current_user_required)):
    """Get current logged in user info"""
    return User(
        id=current_user["id"],
        username=current_user["username"],
        role=current_user["role"],
        is_active=current_user["is_active"]
    )


# ==================== STUDENT ENDPOINTS ====================

@app.post(
    "/students/",
    response_model=schemas.Student,
    status_code=status.HTTP_201_CREATED,
    tags=["Students"]
)
def create_student(student: schemas.StudentCreate, db: Session = Depends(get_db)):
    """Create a new student"""
    return crud.create_student(db=db, student=student)


@app.get(
    "/students/",
    response_model=List[schemas.Student],
    tags=["Students"]
)
def get_students(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    department: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Retrieve all students with pagination and optional department filter"""
    return crud.get_students(db=db, skip=skip, limit=limit, department=department)


@app.get(
    "/students/{student_id}",
    response_model=schemas.Student,
    tags=["Students"]
)
def get_student(student_id: int, db: Session = Depends(get_db)):
    """Retrieve a specific student by ID"""
    student = crud.get_student(db=db, student_id=student_id)
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with ID {student_id} not found"
        )
    return student


@app.put(
    "/students/{student_id}",
    response_model=schemas.Student,
    tags=["Students"]
)
def update_student(
    student_id: int,
    student_update: schemas.StudentUpdate,
    db: Session = Depends(get_db)
):
    """Update student details"""
    return crud.update_student(db=db, student_id=student_id, student_update=student_update)


@app.delete(
    "/students/{student_id}",
    response_model=schemas.MessageResponse,
    tags=["Students"]
)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    """Delete a student and all associated grades"""
    crud.delete_student(db=db, student_id=student_id)
    return {
        "message": f"Student with ID {student_id} successfully deleted",
        "detail": {"student_id": student_id}
    }


# ==================== SUBJECT ENDPOINTS ====================

@app.post(
    "/subjects/",
    response_model=schemas.Subject,
    status_code=status.HTTP_201_CREATED,
    tags=["Subjects"]
)
def create_subject(subject: schemas.SubjectCreate, db: Session = Depends(get_db)):
    """Create a new subject"""
    return crud.create_subject(db=db, subject=subject)


@app.get(
    "/subjects/",
    response_model=List[schemas.Subject],
    tags=["Subjects"]
)
def get_subjects(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Retrieve all subjects"""
    return crud.get_subjects(db=db, skip=skip, limit=limit)


@app.get(
    "/subjects/{subject_id}",
    response_model=schemas.Subject,
    tags=["Subjects"]
)
def get_subject(subject_id: int, db: Session = Depends(get_db)):
    """Retrieve a specific subject by ID"""
    subject = crud.get_subject(db=db, subject_id=subject_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subject with ID {subject_id} not found"
        )
    return subject



# ==================== GRADE ENDPOINTS ====================

@app.post(
    "/grades/",
    response_model=schemas.Grade,
    status_code=status.HTTP_201_CREATED,
    tags=["Grades"]
)
def create_grade(grade: schemas.GradeCreate, db: Session = Depends(get_db)):
    """Create a new grade/performance record"""
    db_grade = crud.create_grade(db=db, grade=grade)
    # Return proper response
    return schemas.Grade(
        id=db_grade.id,
        student_id=db_grade.student_id,
        subject_id=db_grade.subject_id,
        grade=db_grade.grade,
        semester=db_grade.semester,
        exam_type=db_grade.exam_type,
        letter_grade=db_grade.letter_grade,
        created_at=db_grade.created_at,
        student_name=db_grade.student.name if db_grade.student else None,
        subject_name=db_grade.subject.name if db_grade.subject else None
    )


@app.get(
    "/grades/",
    response_model=List[schemas.Grade],
    tags=["Grades"]
)
def get_grades(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    student_id: Optional[int] = None,
    subject_id: Optional[int] = None,
    semester: Optional[str] = None,
    department: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Retrieve grades with optional filters"""
    grades = crud.get_grades(
        db=db, skip=skip, limit=limit,
        student_id=student_id, subject_id=subject_id,
        semester=semester, department=department
    )
    return [
        schemas.Grade(
            id=g.id, student_id=g.student_id, subject_id=g.subject_id,
            grade=g.grade, semester=g.semester, exam_type=g.exam_type,
            letter_grade=g.letter_grade, created_at=g.created_at,
            student_name=g.student.name if g.student else None,
            subject_name=g.subject.name if g.subject else None
        )
        for g in grades
    ]


@app.get(
    "/grades/{grade_id}",
    response_model=schemas.Grade,
    tags=["Grades"]
)
def get_grade(grade_id: int, db: Session = Depends(get_db)):
    """Retrieve a specific grade by ID"""
    grade = crud.get_grade(db=db, grade_id=grade_id)
    if not grade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Grade with ID {grade_id} not found"
        )
    return schemas.Grade(
        id=grade.id, student_id=grade.student_id, subject_id=grade.subject_id,
        grade=grade.grade, semester=grade.semester, exam_type=grade.exam_type,
        letter_grade=grade.letter_grade, created_at=grade.created_at,
        student_name=grade.student.name if grade.student else None,
        subject_name=grade.subject.name if grade.subject else None
    )


@app.put(
    "/grades/{grade_id}",
    response_model=schemas.Grade,
    tags=["Grades"]
)
def update_grade(
    grade_id: int,
    grade_update: schemas.GradeUpdate,
    db: Session = Depends(get_db)
):
    """Update grade details"""
    db_grade = crud.update_grade(db=db, grade_id=grade_id, grade_update=grade_update)
    return schemas.Grade(
        id=db_grade.id, student_id=db_grade.student_id, subject_id=db_grade.subject_id,
        grade=db_grade.grade, semester=db_grade.semester, exam_type=db_grade.exam_type,
        letter_grade=db_grade.letter_grade, created_at=db_grade.created_at,
        student_name=db_grade.student.name if db_grade.student else None,
        subject_name=db_grade.subject.name if db_grade.subject else None
    )


@app.delete(
    "/grades/{grade_id}",
    response_model=schemas.MessageResponse,
    tags=["Grades"]
)
def delete_grade(grade_id: int, db: Session = Depends(get_db)):
    """Delete a grade"""
    crud.delete_grade(db=db, grade_id=grade_id)
    return {
        "message": f"Grade with ID {grade_id} successfully deleted",
        "detail": {"grade_id": grade_id}
    }



# ==================== ANALYTICS ENDPOINTS ====================

@app.get(
    "/analytics/summary",
    response_model=schemas.AnalyticsSummary,
    tags=["Analytics"]
)
def get_analytics_summary(db: Session = Depends(get_db)):
    """Get overall analytics summary"""
    return crud.get_analytics_summary(db=db)


@app.get(
    "/analytics/class-average",
    response_model=List[schemas.ClassAverage],
    tags=["Analytics"]
)
def get_class_average(db: Session = Depends(get_db)):
    """Get average grades grouped by subject"""
    return crud.get_class_average(db=db)


@app.get(
    "/analytics/department-summary",
    response_model=List[schemas.DepartmentSummary],
    tags=["Analytics"]
)
def get_department_summary(db: Session = Depends(get_db)):
    """Get student count and average CGPA per department"""
    return crud.get_department_summary(db=db)


@app.get(
    "/analytics/grade-distribution",
    response_model=List[schemas.GradeDistribution],
    tags=["Analytics"]
)
def get_grade_distribution(db: Session = Depends(get_db)):
    """Get counts of students in each grade bracket (A, B, C, D, F)"""
    return crud.get_grade_distribution(db=db)


@app.get(
    "/analytics/semester-trend",
    response_model=List[schemas.SemesterTrend],
    tags=["Analytics"]
)
def get_semester_trend(db: Session = Depends(get_db)):
    """Get average performance across semesters"""
    return crud.get_semester_trend(db=db)


@app.get(
    "/analytics/top-performers",
    response_model=List[schemas.TopPerformer],
    tags=["Analytics"]
)
def get_top_performers(
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get top N students by CGPA"""
    return crud.get_top_performers(db=db, limit=limit)
