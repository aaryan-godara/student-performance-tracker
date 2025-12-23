"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from datetime import datetime
from typing import Optional, List


# ==================== STUDENT SCHEMAS ====================

class StudentBase(BaseModel):
    """Base schema for student data"""
    roll_number: str = Field(..., min_length=1, max_length=20, description="Unique roll number")
    name: str = Field(..., min_length=1, max_length=100, description="Student name")
    email: EmailStr = Field(..., description="Student email")
    department: str = Field(..., min_length=1, max_length=50, description="Department name")
    semester: int = Field(..., ge=1, le=8, description="Current semester (1-8)")


class StudentCreate(StudentBase):
    """Schema for creating a new student"""
    pass


class StudentUpdate(BaseModel):
    """Schema for updating student details (all fields optional)"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    department: Optional[str] = Field(None, min_length=1, max_length=50)
    semester: Optional[int] = Field(None, ge=1, le=8)
    cgpa: Optional[float] = Field(None, ge=0, le=10)


class Student(StudentBase):
    """Schema for student response with ID and timestamps"""
    id: int
    cgpa: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== SUBJECT SCHEMAS ====================

class SubjectBase(BaseModel):
    """Base schema for subject data"""
    name: str = Field(..., min_length=1, max_length=100, description="Subject name")
    code: str = Field(..., min_length=1, max_length=20, description="Subject code")
    credits: int = Field(..., ge=1, le=6, description="Credit hours (1-6)")


class SubjectCreate(SubjectBase):
    """Schema for creating a new subject"""
    pass


class Subject(SubjectBase):
    """Schema for subject response with ID and timestamp"""
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== GRADE/PERFORMANCE SCHEMAS ====================

class GradeBase(BaseModel):
    """Base schema for grade data"""
    student_id: int = Field(..., description="Student ID")
    subject_id: int = Field(..., description="Subject ID")
    grade: float = Field(..., ge=0, le=100, description="Grade (0-100)")
    semester: str = Field(..., min_length=1, max_length=20, description="Semester (e.g., Fall 2024)")
    exam_type: str = Field(default="Final", max_length=20, description="Exam type")


class GradeCreate(GradeBase):
    """Schema for creating a new grade"""
    pass


class GradeUpdate(BaseModel):
    """Schema for updating grade details (all fields optional)"""
    grade: Optional[float] = Field(None, ge=0, le=100)
    semester: Optional[str] = Field(None, min_length=1, max_length=20)
    exam_type: Optional[str] = Field(None, max_length=20)


class Grade(GradeBase):
    """Schema for grade response"""
    id: int
    letter_grade: str
    created_at: datetime
    student_name: Optional[str] = None
    subject_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ==================== ANALYTICS SCHEMAS ====================

class ClassAverage(BaseModel):
    """Schema for class average by subject"""
    subject_name: str
    subject_code: str
    average_grade: float
    student_count: int


class DepartmentSummary(BaseModel):
    """Schema for department summary"""
    department: str
    student_count: int
    average_cgpa: float


class GradeDistribution(BaseModel):
    """Schema for grade distribution"""
    letter_grade: str
    count: int
    percentage: float


class SemesterTrend(BaseModel):
    """Schema for semester trend"""
    semester: str
    average_grade: float
    record_count: int


class TopPerformer(BaseModel):
    """Schema for top performer"""
    rank: int
    student_name: str
    roll_number: str
    department: str
    cgpa: float


class AnalyticsSummary(BaseModel):
    """Schema for overall analytics summary"""
    total_students: int
    total_subjects: int
    total_records: int
    average_cgpa: float
    pass_rate: float


# ==================== RESPONSE SCHEMAS ====================

class MessageResponse(BaseModel):
    """Standard message response schema"""
    message: str
    detail: Optional[dict] = None


class ErrorResponse(BaseModel):
    """Error response schema"""
    error: str
    detail: Optional[str] = None
