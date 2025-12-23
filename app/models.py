"""
SQLAlchemy ORM models for database tables
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


def calculate_letter_grade(grade: float) -> str:
    """Convert numerical grade to letter grade"""
    if grade >= 90:
        return "A"
    elif grade >= 80:
        return "B"
    elif grade >= 70:
        return "C"
    elif grade >= 60:
        return "D"
    else:
        return "F"


class Student(Base):
    """
    Student model representing the students table
    Stores all information about enrolled students
    """
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    roll_number = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False, index=True)
    email = Column(String(100), nullable=False)
    department = Column(String(50), nullable=False, index=True)
    semester = Column(Integer, nullable=False)
    cgpa = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationship with performance records
    grades = relationship("PerformanceRecord", back_populates="student", cascade="all, delete-orphan")

    # Add constraints
    __table_args__ = (
        CheckConstraint('semester >= 1 AND semester <= 8', name='check_semester_range'),
        CheckConstraint('cgpa >= 0 AND cgpa <= 10', name='check_cgpa_range'),
    )

    def __repr__(self):
        return f"<Student(id={self.id}, roll_number='{self.roll_number}', name='{self.name}')>"


class Subject(Base):
    """
    Subject model representing the subjects table
    Stores academic course information
    """
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    code = Column(String(20), unique=True, nullable=False, index=True)
    credits = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship with performance records
    grades = relationship("PerformanceRecord", back_populates="subject")

    # Add constraints
    __table_args__ = (
        CheckConstraint('credits >= 1 AND credits <= 6', name='check_credits_range'),
    )

    def __repr__(self):
        return f"<Subject(id={self.id}, code='{self.code}', name='{self.name}')>"


class PerformanceRecord(Base):
    """
    PerformanceRecord model representing the performance_records table
    Tracks student grades for each subject
    """
    __tablename__ = "performance_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    grade = Column(Float, nullable=False)
    letter_grade = Column(String(2), nullable=False)
    semester = Column(String(20), nullable=False, index=True)  # e.g., "Fall 2024"
    exam_type = Column(String(20), default="Final")  # Midterm, Final, Assignment
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    student = relationship("Student", back_populates="grades")
    subject = relationship("Subject", back_populates="grades")

    # Add constraints
    __table_args__ = (
        CheckConstraint('grade >= 0 AND grade <= 100', name='check_grade_range'),
        UniqueConstraint('student_id', 'subject_id', 'semester', 'exam_type',
                        name='unique_student_subject_semester_exam'),
    )

    def __repr__(self):
        return f"<PerformanceRecord(id={self.id}, student_id={self.student_id}, grade={self.grade})>"
