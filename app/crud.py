"""
CRUD operations for database models
"""
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func
from app import models, schemas
from typing import List, Optional
from fastapi import HTTPException


# ==================== STUDENT CRUD ====================

def create_student(db: Session, student: schemas.StudentCreate) -> models.Student:
    """Create a new student in the database"""
    # Check for duplicate roll number
    existing = db.query(models.Student).filter(
        models.Student.roll_number == student.roll_number
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Student with roll number '{student.roll_number}' already exists"
        )
    
    db_student = models.Student(**student.model_dump())
    
    try:
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
        return db_student
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Database error: {str(e)}")


def get_students(db: Session, skip: int = 0, limit: int = 100, 
                 department: Optional[str] = None) -> List[models.Student]:
    """Retrieve all students with pagination and optional filtering"""
    query = db.query(models.Student)
    if department:
        query = query.filter(models.Student.department == department)
    return query.offset(skip).limit(limit).all()


def get_student(db: Session, student_id: int) -> Optional[models.Student]:
    """Get a single student by ID"""
    return db.query(models.Student).filter(models.Student.id == student_id).first()


def get_student_by_roll(db: Session, roll_number: str) -> Optional[models.Student]:
    """Get a single student by roll number"""
    return db.query(models.Student).filter(models.Student.roll_number == roll_number).first()


def update_student(db: Session, student_id: int, 
                   student_update: schemas.StudentUpdate) -> models.Student:
    """Update student details"""
    db_student = get_student(db, student_id)
    
    if not db_student:
        raise HTTPException(status_code=404, detail=f"Student with ID {student_id} not found")
    
    update_data = student_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(db_student, field, value)
    
    try:
        db.commit()
        db.refresh(db_student)
        return db_student
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Database error: {str(e)}")


def delete_student(db: Session, student_id: int) -> bool:
    """Delete a student from the database (cascades to performance records)"""
    db_student = get_student(db, student_id)
    
    if not db_student:
        raise HTTPException(status_code=404, detail=f"Student with ID {student_id} not found")
    
    db.delete(db_student)
    db.commit()
    return True


# ==================== SUBJECT CRUD ====================

def create_subject(db: Session, subject: schemas.SubjectCreate) -> models.Subject:
    """Create a new subject in the database"""
    # Check for duplicate name or code
    existing = db.query(models.Subject).filter(
        (models.Subject.name == subject.name) | (models.Subject.code == subject.code)
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Subject with name '{subject.name}' or code '{subject.code}' already exists"
        )
    
    db_subject = models.Subject(**subject.model_dump())
    
    try:
        db.add(db_subject)
        db.commit()
        db.refresh(db_subject)
        return db_subject
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Database error: {str(e)}")


def get_subjects(db: Session, skip: int = 0, limit: int = 100) -> List[models.Subject]:
    """Retrieve all subjects"""
    return db.query(models.Subject).offset(skip).limit(limit).all()


def get_subject(db: Session, subject_id: int) -> Optional[models.Subject]:
    """Get a single subject by ID"""
    return db.query(models.Subject).filter(models.Subject.id == subject_id).first()


# ==================== GRADE/PERFORMANCE RECORD CRUD ====================

def create_grade(db: Session, grade: schemas.GradeCreate) -> models.PerformanceRecord:
    """Create a new performance record"""
    # Verify student exists
    student = get_student(db, grade.student_id)
    if not student:
        raise HTTPException(status_code=404, detail=f"Student with ID {grade.student_id} not found")
    
    # Verify subject exists
    subject = get_subject(db, grade.subject_id)
    if not subject:
        raise HTTPException(status_code=404, detail=f"Subject with ID {grade.subject_id} not found")
    
    # Check if grade already exists for this combination
    existing = db.query(models.PerformanceRecord).filter(
        models.PerformanceRecord.student_id == grade.student_id,
        models.PerformanceRecord.subject_id == grade.subject_id,
        models.PerformanceRecord.semester == grade.semester,
        models.PerformanceRecord.exam_type == grade.exam_type
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Grade already exists for {student.name} in {subject.name} ({grade.semester}, {grade.exam_type}). Use update instead."
        )
    
    # Calculate letter grade
    letter_grade = models.calculate_letter_grade(grade.grade)
    
    db_grade = models.PerformanceRecord(
        **grade.model_dump(),
        letter_grade=letter_grade
    )
    
    try:
        db.add(db_grade)
        db.commit()
        db.refresh(db_grade)
        
        # Update student CGPA
        update_student_cgpa(db, grade.student_id)
        
        return db_grade
    except IntegrityError as e:
        db.rollback()
        error_str = str(e).lower()
        if "unique" in error_str:
            raise HTTPException(
                status_code=400,
                detail="Grade already exists for this student-subject-semester-exam combination"
            )
        raise HTTPException(status_code=400, detail="Failed to add grade. Please try again.")


def get_grades(db: Session, skip: int = 0, limit: int = 100,
               student_id: Optional[int] = None,
               subject_id: Optional[int] = None,
               semester: Optional[str] = None,
               department: Optional[str] = None) -> List[models.PerformanceRecord]:
    """Retrieve grades with filtering options"""
    query = db.query(models.PerformanceRecord)
    
    if student_id:
        query = query.filter(models.PerformanceRecord.student_id == student_id)
    if subject_id:
        query = query.filter(models.PerformanceRecord.subject_id == subject_id)
    if semester:
        query = query.filter(models.PerformanceRecord.semester == semester)
    if department:
        query = query.join(models.Student).filter(models.Student.department == department)
    
    return query.offset(skip).limit(limit).all()


def get_grade(db: Session, grade_id: int) -> Optional[models.PerformanceRecord]:
    """Get a single grade by ID"""
    return db.query(models.PerformanceRecord).filter(
        models.PerformanceRecord.id == grade_id
    ).first()


def update_grade(db: Session, grade_id: int, 
                 grade_update: schemas.GradeUpdate) -> models.PerformanceRecord:
    """Update grade details"""
    db_grade = get_grade(db, grade_id)
    
    if not db_grade:
        raise HTTPException(status_code=404, detail=f"Grade with ID {grade_id} not found")
    
    update_data = grade_update.model_dump(exclude_unset=True)
    
    # Recalculate letter grade if grade is updated
    if 'grade' in update_data:
        update_data['letter_grade'] = models.calculate_letter_grade(update_data['grade'])
    
    for field, value in update_data.items():
        setattr(db_grade, field, value)
    
    try:
        db.commit()
        db.refresh(db_grade)
        
        # Update student CGPA
        update_student_cgpa(db, db_grade.student_id)
        
        return db_grade
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Database error: {str(e)}")


def delete_grade(db: Session, grade_id: int) -> bool:
    """Delete a grade from the database"""
    db_grade = get_grade(db, grade_id)
    
    if not db_grade:
        raise HTTPException(status_code=404, detail=f"Grade with ID {grade_id} not found")
    
    student_id = db_grade.student_id
    db.delete(db_grade)
    db.commit()
    
    # Update student CGPA
    update_student_cgpa(db, student_id)
    
    return True


def update_student_cgpa(db: Session, student_id: int) -> None:
    """Recalculate and update student's CGPA based on all grades"""
    grades = db.query(models.PerformanceRecord).filter(
        models.PerformanceRecord.student_id == student_id
    ).all()
    
    if grades:
        # Convert percentage grades to GPA (10-point scale)
        total_gpa = sum(g.grade / 10 for g in grades)
        cgpa = round(total_gpa / len(grades), 2)
    else:
        cgpa = 0.0
    
    student = get_student(db, student_id)
    if student:
        student.cgpa = cgpa
        db.commit()


# ==================== ANALYTICS FUNCTIONS ====================

def get_class_average(db: Session) -> List[dict]:
    """Get average grades grouped by subject"""
    result = db.query(
        models.Subject.name.label('subject_name'),
        models.Subject.code.label('subject_code'),
        func.avg(models.PerformanceRecord.grade).label('average_grade'),
        func.count(models.PerformanceRecord.id).label('student_count')
    ).join(
        models.PerformanceRecord, models.Subject.id == models.PerformanceRecord.subject_id
    ).group_by(models.Subject.id, models.Subject.name, models.Subject.code).all()
    
    return [
        {
            "subject_name": r.subject_name,
            "subject_code": r.subject_code,
            "average_grade": round(r.average_grade, 2) if r.average_grade else 0,
            "student_count": r.student_count
        }
        for r in result
    ]


def get_department_summary(db: Session) -> List[dict]:
    """Get student count and average CGPA per department"""
    result = db.query(
        models.Student.department,
        func.count(models.Student.id).label('student_count'),
        func.avg(models.Student.cgpa).label('average_cgpa')
    ).group_by(models.Student.department).all()
    
    return [
        {
            "department": r.department,
            "student_count": r.student_count,
            "average_cgpa": round(r.average_cgpa, 2) if r.average_cgpa else 0
        }
        for r in result
    ]


def get_grade_distribution(db: Session) -> List[dict]:
    """Get counts of students in each grade bracket"""
    result = db.query(
        models.PerformanceRecord.letter_grade,
        func.count(models.PerformanceRecord.id).label('count')
    ).group_by(models.PerformanceRecord.letter_grade).all()
    
    total = sum(r.count for r in result) if result else 1
    
    # Ensure all grades are represented
    grade_order = ['A', 'B', 'C', 'D', 'F']
    grade_counts = {r.letter_grade: r.count for r in result}
    
    return [
        {
            "letter_grade": grade,
            "count": grade_counts.get(grade, 0),
            "percentage": round((grade_counts.get(grade, 0) / total) * 100, 2)
        }
        for grade in grade_order
    ]


def get_semester_trend(db: Session) -> List[dict]:
    """Get average performance across semesters"""
    result = db.query(
        models.PerformanceRecord.semester,
        func.avg(models.PerformanceRecord.grade).label('average_grade'),
        func.count(models.PerformanceRecord.id).label('record_count')
    ).group_by(models.PerformanceRecord.semester).order_by(
        models.PerformanceRecord.semester
    ).all()
    
    return [
        {
            "semester": r.semester,
            "average_grade": round(r.average_grade, 2) if r.average_grade else 0,
            "record_count": r.record_count
        }
        for r in result
    ]


def get_top_performers(db: Session, limit: int = 10) -> List[dict]:
    """Get top N students by CGPA"""
    result = db.query(models.Student).filter(
        models.Student.cgpa > 0
    ).order_by(models.Student.cgpa.desc()).limit(limit).all()
    
    return [
        {
            "rank": idx + 1,
            "student_name": student.name,
            "roll_number": student.roll_number,
            "department": student.department,
            "cgpa": student.cgpa
        }
        for idx, student in enumerate(result)
    ]


def get_analytics_summary(db: Session) -> dict:
    """Get overall analytics summary"""
    total_students = db.query(func.count(models.Student.id)).scalar() or 0
    total_subjects = db.query(func.count(models.Subject.id)).scalar() or 0
    total_records = db.query(func.count(models.PerformanceRecord.id)).scalar() or 0
    
    avg_cgpa = db.query(func.avg(models.Student.cgpa)).scalar() or 0
    
    # Calculate pass rate (grade >= 60)
    total_grades = db.query(func.count(models.PerformanceRecord.id)).scalar() or 1
    passing_grades = db.query(func.count(models.PerformanceRecord.id)).filter(
        models.PerformanceRecord.grade >= 60
    ).scalar() or 0
    
    pass_rate = round((passing_grades / total_grades) * 100, 2) if total_grades > 0 else 0
    
    return {
        "total_students": total_students,
        "total_subjects": total_subjects,
        "total_records": total_records,
        "average_cgpa": round(avg_cgpa, 2) if avg_cgpa else 0,
        "pass_rate": pass_rate
    }
