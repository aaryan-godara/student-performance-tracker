"""
Script to seed the database with sample data
Generates 50+ students, 8+ subjects, and 200+ performance records
"""
import sys
import os
import random

# Add parent directory to path to import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models import Student, Subject, PerformanceRecord, calculate_letter_grade

# Sample data
DEPARTMENTS = ["Computer Science", "Electronics", "Mechanical", "Civil", "Electrical"]

SUBJECTS = [
    {"name": "Data Structures & Algorithms", "code": "CS201", "credits": 4},
    {"name": "Database Management Systems", "code": "CS301", "credits": 4},
    {"name": "Operating Systems", "code": "CS302", "credits": 3},
    {"name": "Computer Networks", "code": "CS401", "credits": 3},
    {"name": "Machine Learning", "code": "CS501", "credits": 4},
    {"name": "Web Development", "code": "CS202", "credits": 3},
    {"name": "Mathematics III", "code": "MA201", "credits": 4},
    {"name": "Physics II", "code": "PH102", "credits": 3},
    {"name": "Engineering Drawing", "code": "ME101", "credits": 2},
    {"name": "Digital Electronics", "code": "EC201", "credits": 3},
]

SEMESTERS = ["Fall 2023", "Spring 2024", "Fall 2024"]

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Shaurya", "Atharva", "Advik", "Pranav", "Advaith",
    "Aarush", "Kabir", "Ritvik", "Anirudh", "Dhruv", "Ananya", "Saanvi",
    "Aanya", "Aadhya", "Aaradhya", "Anvi", "Prisha", "Myra", "Sara", "Ira",
    "Navya", "Anika", "Pari", "Kiara", "Diya", "Riya", "Shreya", "Tanvi",
    "Kavya", "Ishita", "Neha", "Pooja", "Rahul", "Amit", "Vikram", "Rohan",
    "Karan", "Nikhil", "Sanjay", "Deepak"
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Singh", "Kumar", "Patel", "Reddy", "Rao",
    "Nair", "Menon", "Iyer", "Pillai", "Das", "Bose", "Sen", "Mukherjee",
    "Banerjee", "Chatterjee", "Ghosh", "Roy", "Joshi", "Kulkarni", "Deshmukh",
    "Patil", "Jadhav", "More", "Pawar", "Shinde", "Kadam", "Gaikwad"
]


def generate_roll_number(dept_code: str, year: int, number: int) -> str:
    """Generate a roll number like CS2023001"""
    return f"{dept_code}{year}{number:03d}"


def generate_email(name: str, roll: str) -> str:
    """Generate email from name and roll number"""
    return f"{name.lower().replace(' ', '.')}.{roll.lower()}@university.edu"


def create_sample_students(db: Session, num_students: int = 55) -> list:
    """Create sample students"""
    students = []
    dept_codes = {"Computer Science": "CS", "Electronics": "EC", "Mechanical": "ME", 
                  "Civil": "CE", "Electrical": "EE"}
    
    dept_counters = {dept: 1 for dept in DEPARTMENTS}
    
    for i in range(num_students):
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        name = f"{first_name} {last_name}"
        department = random.choice(DEPARTMENTS)
        semester = random.randint(1, 8)
        year = 2024 - (semester // 2)
        
        roll_number = generate_roll_number(
            dept_codes[department], 
            year, 
            dept_counters[department]
        )
        dept_counters[department] += 1
        
        email = generate_email(name, roll_number)
        
        student = Student(
            roll_number=roll_number,
            name=name,
            email=email,
            department=department,
            semester=semester,
            cgpa=0.0
        )
        students.append(student)
    
    db.add_all(students)
    db.commit()
    
    # Refresh to get IDs
    for student in students:
        db.refresh(student)
    
    print(f"✓ Created {num_students} sample students")
    return students


def create_sample_subjects(db: Session) -> list:
    """Create sample subjects"""
    subjects = []
    
    for subj_data in SUBJECTS:
        subject = Subject(**subj_data)
        subjects.append(subject)
    
    db.add_all(subjects)
    db.commit()
    
    # Refresh to get IDs
    for subject in subjects:
        db.refresh(subject)
    
    print(f"✓ Created {len(SUBJECTS)} sample subjects")
    return subjects


def create_sample_grades(db: Session, students: list, subjects: list, 
                         num_records: int = 220) -> None:
    """Create sample performance records"""
    records = []
    created_combinations = set()
    
    attempts = 0
    max_attempts = num_records * 3
    
    while len(records) < num_records and attempts < max_attempts:
        attempts += 1
        student = random.choice(students)
        subject = random.choice(subjects)
        semester = random.choice(SEMESTERS)
        exam_type = random.choice(["Midterm", "Final"])
        
        # Create unique key
        key = (student.id, subject.id, semester, exam_type)
        if key in created_combinations:
            continue
        
        created_combinations.add(key)
        
        # Generate grade with realistic distribution
        # Higher probability of B and C grades
        grade_weights = [15, 30, 30, 15, 10]  # A, B, C, D, F
        grade_range = random.choices(
            [(90, 100), (80, 89), (70, 79), (60, 69), (40, 59)],
            weights=grade_weights
        )[0]
        grade = round(random.uniform(grade_range[0], grade_range[1]), 1)
        
        record = PerformanceRecord(
            student_id=student.id,
            subject_id=subject.id,
            grade=grade,
            letter_grade=calculate_letter_grade(grade),
            semester=semester,
            exam_type=exam_type
        )
        records.append(record)
    
    db.add_all(records)
    db.commit()
    print(f"✓ Created {len(records)} sample performance records")


def update_all_cgpas(db: Session, students: list) -> None:
    """Update CGPA for all students based on their grades"""
    for student in students:
        grades = db.query(PerformanceRecord).filter(
            PerformanceRecord.student_id == student.id
        ).all()
        
        if grades:
            total_gpa = sum(g.grade / 10 for g in grades)
            student.cgpa = round(total_gpa / len(grades), 2)
        else:
            student.cgpa = 0.0
    
    db.commit()
    print("✓ Updated CGPA for all students")


def seed_database():
    """Main function to seed the database"""
    print("=" * 60)
    print("Student Performance Tracker - Database Seeder")
    print("=" * 60)
    
    # Initialize database
    print("\n1. Initializing database...")
    init_db()
    print("✓ Database initialized")
    
    # Create session
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_students = db.query(Student).count()
        if existing_students > 0:
            response = input(f"\nDatabase already contains {existing_students} students. Clear and reseed? (yes/no): ")
            if response.lower() != 'yes':
                print("Seeding cancelled.")
                return
            
            # Clear existing data
            print("\n2. Clearing existing data...")
            db.query(PerformanceRecord).delete()
            db.query(Student).delete()
            db.query(Subject).delete()
            db.commit()
            print("✓ Existing data cleared")
        
        # Create sample data
        print("\n3. Creating sample subjects...")
        subjects = create_sample_subjects(db)
        
        print("\n4. Creating sample students...")
        students = create_sample_students(db, num_students=55)
        
        print("\n5. Creating sample performance records...")
        create_sample_grades(db, students, subjects, num_records=220)
        
        print("\n6. Updating student CGPAs...")
        update_all_cgpas(db, students)
        
        # Display summary
        print("\n" + "=" * 60)
        print("DATABASE SEEDING COMPLETED SUCCESSFULLY")
        print("=" * 60)
        
        total_students = db.query(Student).count()
        total_subjects = db.query(Subject).count()
        total_records = db.query(PerformanceRecord).count()
        
        print(f"\n📊 Summary:")
        print(f"   👨‍🎓 Total Students: {total_students}")
        print(f"   📚 Total Subjects: {total_subjects}")
        print(f"   📝 Total Performance Records: {total_records}")
        
        print("\n📈 Department Distribution:")
        from sqlalchemy import func
        dept_stats = db.query(
            Student.department,
            func.count(Student.id),
            func.avg(Student.cgpa)
        ).group_by(Student.department).all()
        
        for dept, count, avg_cgpa in sorted(dept_stats, key=lambda x: x[1], reverse=True):
            print(f"   • {dept}: {count} students (Avg CGPA: {avg_cgpa:.2f})")
        
        print("\n📊 Grade Distribution:")
        grade_stats = db.query(
            PerformanceRecord.letter_grade,
            func.count(PerformanceRecord.id)
        ).group_by(PerformanceRecord.letter_grade).all()
        
        for grade, count in sorted(grade_stats, key=lambda x: x[0]):
            print(f"   • Grade {grade}: {count} records")
        
        print("\n" + "=" * 60)
        print("You can now start the API and Dashboard!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
