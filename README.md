# 🎓 Student Performance Tracker

A comprehensive full-stack Student Performance Tracking System built with FastAPI, PostgreSQL, and Plotly Dash, featuring RESTful APIs, real-time analytics, and automatic dashboard updates.

---

## ✨ Features

### Backend (FastAPI)
- ✅ RESTful API endpoints for complete CRUD operations
- ✅ Student management (Create, Read, Update, Delete)
- ✅ Subject management
- ✅ Grade/Performance record management
- ✅ Analytics endpoints for aggregated data
- ✅ Automatic API documentation with Swagger UI
- ✅ Comprehensive error handling with proper HTTP status codes
- ✅ Input validation using Pydantic schemas

### Database (PostgreSQL/SQLite)
- ✅ Normalized relational schema design
- ✅ Three main tables: `students`, `subjects`, `performance_records`
- ✅ Foreign key constraints for referential integrity
- ✅ Check constraints for data validation
- ✅ Automatic timestamp tracking
- ✅ 55+ pre-populated sample student records
- ✅ 220+ sample performance records

### Dashboard (Plotly Dash)
- ✅ Interactive analytics dashboard
- ✅ Real-time data visualization
- ✅ Five main charts:
  - Bar Chart: Average grades by subject
  - Pie Chart: Grade distribution (A, B, C, D, F)
  - Line Chart: Performance trends over semesters
  - Bar Chart: Department comparison
  - Histogram: CGPA distribution
- ✅ Department and Semester filter dropdowns
- ✅ Auto-refresh every 5 seconds
- ✅ Top 10 performers table
- ✅ Live statistics cards

---

## 🛠️ Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Backend Framework** | FastAPI | 0.109.0 |
| **Database** | PostgreSQL/SQLite | 12+ |
| **ORM** | SQLAlchemy | 2.0.25 |
| **Dashboard** | Plotly Dash | 2.14.2 |
| **Data Visualization** | Plotly | 5.18.0 |
| **Data Processing** | Pandas | 2.1.4 |
| **Validation** | Pydantic | 2.5.3 |
| **ASGI Server** | Uvicorn | 0.27.0 |
| **Language** | Python | 3.8+ |

---

## 📁 Project Structure

```
student-performance-tracker/
│
├── app/                          # Backend application
│   ├── __init__.py
│   ├── main.py                   # FastAPI application & endpoints
│   ├── database.py               # Database configuration
│   ├── models.py                 # SQLAlchemy ORM models
│   ├── schemas.py                # Pydantic validation schemas
│   └── crud.py                   # Database operations
│
├── dashboard/                    # Analytics dashboard
│   ├── __init__.py
│   └── dash_app.py              # Plotly Dash application
│
├── scripts/                      # Utility scripts
│   ├── __init__.py
│   └── seed_data.py             # Database seeder
│
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables template
└── README.md                     # Project documentation
```

---

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8 or higher
- PostgreSQL 12+ (optional, SQLite works by default)
- pip (Python package manager)

### 1. Navigate to Project Directory
```bash
cd student-performance-tracker
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
```bash
# Copy the example environment file
copy .env.example .env

# For SQLite (default - no changes needed)
# For PostgreSQL, edit .env:
# DATABASE_URL=postgresql://username:password@localhost:5432/student_performance_db
```

### 5. Initialize Database with Sample Data
```bash
python scripts/seed_data.py
```

This will:
- Create all database tables
- Insert 55+ sample students across 5 departments
- Insert 10 academic subjects
- Generate 220+ sample performance records
- Calculate CGPA for all students
- Display seeding summary

---

## 🎯 Running the Application

### Start the Backend API

**Terminal 1:**
```bash
cd student-performance-tracker
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**API will be available at:**
- API: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Start the Dashboard

**Terminal 2:**
```bash
cd student-performance-tracker
python dashboard/dash_app.py
```

**Dashboard will be available at:**
- Dashboard: http://127.0.0.1:8050

---

## 📡 API Documentation

### Base URL
```
http://localhost:8000
```

### Endpoints

#### **Students Management**

| Method | Endpoint | Description | Status Code |
|--------|----------|-------------|-------------|
| POST | `/students/` | Create a new student | 201 |
| GET | `/students/` | Get all students (paginated) | 200 |
| GET | `/students/{id}` | Get specific student | 200/404 |
| PUT | `/students/{id}` | Update student | 200/404 |
| DELETE | `/students/{id}` | Delete student | 200/404 |

#### **Subjects Management**

| Method | Endpoint | Description | Status Code |
|--------|----------|-------------|-------------|
| POST | `/subjects/` | Create a new subject | 201 |
| GET | `/subjects/` | Get all subjects | 200 |
| GET | `/subjects/{id}` | Get specific subject | 200/404 |

#### **Grades/Performance Records**

| Method | Endpoint | Description | Status Code |
|--------|----------|-------------|-------------|
| POST | `/grades/` | Create a new grade | 201 |
| GET | `/grades/` | Get all grades (with filters) | 200 |
| GET | `/grades/{id}` | Get specific grade | 200/404 |
| PUT | `/grades/{id}` | Update grade | 200/404 |
| DELETE | `/grades/{id}` | Delete grade | 200/404 |

#### **Analytics**

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/analytics/summary` | Overall statistics |
| GET | `/analytics/class-average` | Average grades by subject |
| GET | `/analytics/department-summary` | Stats per department |
| GET | `/analytics/grade-distribution` | Grade bracket counts |
| GET | `/analytics/semester-trend` | Performance over time |
| GET | `/analytics/top-performers` | Top N students by CGPA |

#### **Health Check**

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | API health status |

---

## 📝 API Request Examples

### 1. Create a Student
```bash
curl -X POST "http://localhost:8000/students/" \
  -H "Content-Type: application/json" \
  -d '{
    "roll_number": "CS2024001",
    "name": "John Doe",
    "email": "john.doe@university.edu",
    "department": "Computer Science",
    "semester": 3
  }'
```

### 2. Get All Students
```bash
curl -X GET "http://localhost:8000/students/"
```

### 3. Create a Grade
```bash
curl -X POST "http://localhost:8000/grades/" \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": 1,
    "subject_id": 1,
    "grade": 85.5,
    "semester": "Fall 2024",
    "exam_type": "Final"
  }'
```

### 4. Get Analytics Summary
```bash
curl -X GET "http://localhost:8000/analytics/summary"
```

### 5. Get Top Performers
```bash
curl -X GET "http://localhost:8000/analytics/top-performers?limit=5"
```

---

## 🔍 Database Schema

### Students Table
```sql
CREATE TABLE students (
    id SERIAL PRIMARY KEY,
    roll_number VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    department VARCHAR(50) NOT NULL,
    semester INTEGER NOT NULL CHECK (semester >= 1 AND semester <= 8),
    cgpa FLOAT DEFAULT 0.0 CHECK (cgpa >= 0 AND cgpa <= 10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP
);
```

### Subjects Table
```sql
CREATE TABLE subjects (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    code VARCHAR(20) UNIQUE NOT NULL,
    credits INTEGER NOT NULL CHECK (credits >= 1 AND credits <= 6),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Performance Records Table
```sql
CREATE TABLE performance_records (
    id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES students(id) ON DELETE CASCADE,
    subject_id INTEGER REFERENCES subjects(id) ON DELETE CASCADE,
    grade FLOAT NOT NULL CHECK (grade >= 0 AND grade <= 100),
    letter_grade VARCHAR(2) NOT NULL,
    semester VARCHAR(20) NOT NULL,
    exam_type VARCHAR(20) DEFAULT 'Final',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    UNIQUE(student_id, subject_id, semester, exam_type)
);
```

---

## 🎨 Dashboard Features

### Real-Time Visualizations

1. **Average Grades by Subject (Bar Chart)**
   - Horizontal bar chart showing average grades per subject
   - Color-coded by grade value

2. **Grade Distribution (Pie Chart)**
   - Shows percentage of A, B, C, D, F grades
   - Color-coded for easy identification

3. **Semester Trend (Line Chart)**
   - Tracks average performance over semesters
   - Shows improvement or decline patterns

4. **Department Comparison (Bar Chart)**
   - Compares average CGPA across departments
   - Shows student count per department

5. **CGPA Distribution (Histogram)**
   - Shows distribution of student CGPAs
   - Helps identify performance clusters

### Dashboard Controls

- **Department Filter**: Filter all visualizations by department
- **Semester Filter**: Filter grades by academic semester
- **Auto-Refresh**: Updates every 5 seconds automatically
- **Statistics Cards**: Real-time counts and averages

---

## 🐛 Troubleshooting

### Issue: Database Connection Error
**Solution:**
- Verify DATABASE_URL in `.env` file
- For SQLite, ensure the path is correct
- For PostgreSQL, ensure the server is running

### Issue: Port Already in Use
**Solution:**
```bash
# Change API port
uvicorn app.main:app --port 8001

# Change Dashboard port (edit dash_app.py)
app.run_server(port=8051)
```

### Issue: Module Not Found
**Solution:**
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

---

## 📊 Sample Data

The seeder script populates the database with:
- **55+ Students** across 5 departments (CS, EC, ME, CE, EE)
- **10 Subjects** with varying credit hours
- **220+ Performance Records** across 3 semesters
- **Realistic Grade Distribution**: Weighted towards B and C grades

---

## 🎓 Educational Objectives Achieved

✅ **Backend Development**
- RESTful API design principles
- HTTP status code handling
- Request validation and error handling
- Modular code architecture

✅ **Database Design**
- Normalized relational schema
- Foreign key relationships
- Data integrity constraints
- ORM usage with SQLAlchemy

✅ **Frontend Visualization**
- Interactive dashboards
- Real-time data updates
- Multiple chart types
- Responsive UI design

✅ **Full-Stack Integration**
- API-Database communication
- Dashboard-API integration
- Real-time synchronization

---

## 📄 License

This project is created for educational purposes as part of CA-2 for CSR210 - Advanced Programming and Database Systems at LPU.

---

**Happy Coding! 🚀🎓**
