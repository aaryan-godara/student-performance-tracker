"""
Interactive Dashboard using Plotly Dash
Real-time analytics for Student Performance Tracker
With separate Login Page and Dashboard
"""
import dash
from dash import dcc, html, Input, Output, State, dash_table
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv
from datetime import datetime
import sys
import requests

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
load_dotenv()

# Database configuration
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'performance.db')}")
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

# Create database engine
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def fetch_students_data():
    """Fetch all students from database"""
    session = SessionLocal()
    try:
        query = "SELECT * FROM students"
        df = pd.read_sql(query, session.bind)
        return df
    except Exception as e:
        print(f"Error fetching students: {e}")
        return pd.DataFrame()
    finally:
        session.close()


def fetch_subjects_data():
    """Fetch all subjects from database"""
    session = SessionLocal()
    try:
        query = "SELECT * FROM subjects"
        df = pd.read_sql(query, session.bind)
        return df
    except Exception as e:
        print(f"Error fetching subjects: {e}")
        return pd.DataFrame()
    finally:
        session.close()


def fetch_grades_data():
    """Fetch all performance records with student and subject info"""
    session = SessionLocal()
    try:
        query = """
            SELECT pr.*, s.name as student_name, s.department, sub.name as subject_name, sub.code as subject_code
            FROM performance_records pr
            JOIN students s ON pr.student_id = s.id
            JOIN subjects sub ON pr.subject_id = sub.id
        """
        df = pd.read_sql(query, session.bind)
        return df
    except Exception as e:
        print(f"Error fetching grades: {e}")
        return pd.DataFrame()
    finally:
        session.close()


# Initialize Dash app with multi-page support
app = dash.Dash(
    __name__,
    title="Student Performance Dashboard",
    update_title="Updating...",
    suppress_callback_exceptions=True
)

# Color scheme
COLORS = {
    'primary': '#3498db',
    'success': '#2ecc71',
    'warning': '#f39c12',
    'danger': '#e74c3c',
    'info': '#9b59b6',
    'dark': '#2c3e50',
    'light': '#ecf0f1',
    'white': '#ffffff'
}

# Common styles
input_style = {
    'width': '100%',
    'padding': '12px',
    'marginBottom': '15px',
    'borderRadius': '8px',
    'border': '1px solid #ddd',
    'fontSize': '14px'
}

button_style = {
    'padding': '12px 24px',
    'borderRadius': '8px',
    'border': 'none',
    'cursor': 'pointer',
    'fontWeight': 'bold',
    'fontSize': '14px'
}

card_style = {
    'backgroundColor': COLORS['white'],
    'padding': '20px',
    'borderRadius': '10px',
    'boxShadow': '0 2px 10px rgba(0,0,0,0.1)',
    'marginBottom': '20px'
}


# ==================== LOGIN PAGE LAYOUT ====================
def create_login_page():
    return html.Div([
        html.Div([
            # Login Card
            html.Div([
                html.Div([
                    html.H1("🎓", style={'fontSize': '60px', 'marginBottom': '10px'}),
                    html.H2("Student Performance Tracker", 
                           style={'color': COLORS['dark'], 'marginBottom': '5px'}),
                    html.P("Sign in to access the dashboard",
                          style={'color': '#7f8c8d', 'marginBottom': '30px'})
                ], style={'textAlign': 'center'}),
                
                html.Div([
                    html.Label("Username", style={'fontWeight': 'bold', 'marginBottom': '5px', 'display': 'block'}),
                    dcc.Input(
                        id='login-username',
                        type='text',
                        placeholder='Enter username',
                        style=input_style
                    ),
                    
                    html.Label("Password", style={'fontWeight': 'bold', 'marginBottom': '5px', 'display': 'block'}),
                    dcc.Input(
                        id='login-password',
                        type='password',
                        placeholder='Enter password',
                        style=input_style
                    ),
                    
                    html.Button(
                        'Sign In',
                        id='login-btn',
                        n_clicks=0,
                        style={
                            **button_style,
                            'width': '100%',
                            'backgroundColor': COLORS['primary'],
                            'color': 'white',
                            'marginTop': '10px'
                        }
                    ),
                    
                    html.Div(id='login-message', style={'marginTop': '15px', 'textAlign': 'center'}),
                    
                    html.Hr(style={'margin': '25px 0', 'borderColor': '#eee'}),
                    
                    html.Div([
                        html.P("Demo Credentials:", style={'fontWeight': 'bold', 'marginBottom': '5px', 'color': COLORS['dark']}),
                        html.P("👤 admin / admin123", style={'margin': '3px 0', 'color': '#7f8c8d', 'fontSize': '13px'}),
                        html.P("👤 faculty / faculty123", style={'margin': '3px 0', 'color': '#7f8c8d', 'fontSize': '13px'})
                    ], style={'textAlign': 'center'})
                ])
            ], style={
                'backgroundColor': COLORS['white'],
                'padding': '40px',
                'borderRadius': '15px',
                'boxShadow': '0 10px 40px rgba(0,0,0,0.1)',
                'width': '380px',
                'maxWidth': '90%'
            })
        ], style={
            'display': 'flex',
            'justifyContent': 'center',
            'alignItems': 'center',
            'minHeight': '100vh',
            'background': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
        })
    ])


# ==================== DASHBOARD PAGE LAYOUT ====================
def create_dashboard_page():
    return html.Div([
        # Header with logout
        html.Div([
            html.Div([
                html.H1("🎓 Student Performance Tracker Dashboard",
                       style={'color': COLORS['dark'], 'margin': 0, 'fontSize': '24px'}),
                html.P("Real-time Academic Analytics and Monitoring",
                      style={'color': '#7f8c8d', 'margin': 0, 'fontSize': '14px'})
            ], style={'flex': 1}),
            html.Div([
                html.Span(id='welcome-user', style={'marginRight': '15px', 'color': COLORS['dark']}),
                html.Button('Logout', id='logout-btn', n_clicks=0,
                           style={**button_style, 'backgroundColor': COLORS['danger'], 'color': 'white', 'padding': '8px 16px'})
            ], style={'display': 'flex', 'alignItems': 'center'})
        ], style={
            'display': 'flex',
            'justifyContent': 'space-between',
            'alignItems': 'center',
            'backgroundColor': COLORS['light'],
            'padding': '15px 30px',
            'marginBottom': '20px'
        }),
        
        # CRUD Forms Section
        html.Div([
            dcc.Tabs(id='crud-tabs', value='add-student', children=[
                dcc.Tab(label='➕ Add Student', value='add-student'),
                dcc.Tab(label='📚 Add Subject', value='add-subject'),
                dcc.Tab(label='📝 Add Grade', value='add-grade'),
            ], style={'marginBottom': '15px'}),
            html.Div(id='crud-form-content')
        ], style={**card_style, 'margin': '0 20px 20px 20px'}),
        
        # Filter Section
        html.Div([
            html.Div([
                html.Label("Filter by Department:", style={'fontWeight': 'bold', 'fontSize': 14}),
                dcc.Dropdown(id='department-filter', placeholder="All departments", style={'width': '100%'})
            ], style={'flex': 1, 'padding': '0 10px'}),
            html.Div([
                html.Label("Filter by Semester:", style={'fontWeight': 'bold', 'fontSize': 14}),
                dcc.Dropdown(id='semester-filter', placeholder="All semesters", style={'width': '100%'})
            ], style={'flex': 1, 'padding': '0 10px'})
        ], style={'display': 'flex', 'padding': '0 10px', 'marginBottom': '20px'}),
        
        # Statistics Cards
        html.Div([
            html.Div([
                html.Div([
                    html.H3(id='total-students', children='0', style={'color': COLORS['primary'], 'margin': 0, 'fontSize': 32}),
                    html.P('Total Students', style={'color': '#7f8c8d', 'margin': 0})
                ], style={'backgroundColor': COLORS['white'], 'padding': '20px', 'borderRadius': '10px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.1)', 'textAlign': 'center'})
            ], style={'flex': 1, 'padding': '0 10px'}),
            html.Div([
                html.Div([
                    html.H3(id='average-cgpa', children='0.00', style={'color': COLORS['success'], 'margin': 0, 'fontSize': 32}),
                    html.P('Average CGPA', style={'color': '#7f8c8d', 'margin': 0})
                ], style={'backgroundColor': COLORS['white'], 'padding': '20px', 'borderRadius': '10px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.1)', 'textAlign': 'center'})
            ], style={'flex': 1, 'padding': '0 10px'}),
            html.Div([
                html.Div([
                    html.H3(id='pass-rate', children='0%', style={'color': COLORS['warning'], 'margin': 0, 'fontSize': 32}),
                    html.P('Pass Rate', style={'color': '#7f8c8d', 'margin': 0})
                ], style={'backgroundColor': COLORS['white'], 'padding': '20px', 'borderRadius': '10px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.1)', 'textAlign': 'center'})
            ], style={'flex': 1, 'padding': '0 10px'}),
            html.Div([
                html.Div([
                    html.H3(id='total-subjects', children='0', style={'color': COLORS['info'], 'margin': 0, 'fontSize': 32}),
                    html.P('Total Subjects', style={'color': '#7f8c8d', 'margin': 0})
                ], style={'backgroundColor': COLORS['white'], 'padding': '20px', 'borderRadius': '10px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.1)', 'textAlign': 'center'})
            ], style={'flex': 1, 'padding': '0 10px'})
        ], style={'display': 'flex', 'padding': '0 10px', 'marginBottom': '30px'}),
        
        # Charts Row 1
        html.Div([
            html.Div([dcc.Graph(id='subject-average-chart')], style={'flex': 1, 'padding': '0 10px'}),
            html.Div([dcc.Graph(id='grade-distribution-chart')], style={'flex': 1, 'padding': '0 10px'})
        ], style={'display': 'flex', 'marginBottom': '30px'}),
        
        # Charts Row 2
        html.Div([dcc.Graph(id='semester-trend-chart')], style={'padding': '0 20px', 'marginBottom': '30px'}),
        
        # Charts Row 3
        html.Div([
            html.Div([dcc.Graph(id='department-comparison-chart')], style={'flex': 1, 'padding': '0 10px'}),
            html.Div([dcc.Graph(id='cgpa-distribution-chart')], style={'flex': 1, 'padding': '0 10px'})
        ], style={'display': 'flex', 'marginBottom': '30px'}),
        
        # Top Performers Table
        html.Div([
            html.H3("🏆 Top 10 Performers", style={'color': COLORS['dark'], 'textAlign': 'center', 'marginBottom': 20}),
            html.Div(id='top-performers-table')
        ], style={**card_style, 'margin': '0 20px'}),
        
        # Footer
        html.Div([
            html.P(id='last-updated', style={'textAlign': 'center', 'color': '#95a5a6', 'fontSize': 14})
        ], style={'padding': '20px'}),
        
        # Auto-refresh interval
        dcc.Interval(id='interval-component', interval=5*1000, n_intervals=0)
    ], style={'backgroundColor': '#f5f7fa', 'minHeight': '100vh', 'fontFamily': 'Arial, sans-serif'})


# ==================== MAIN APP LAYOUT ====================
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    dcc.Store(id='jwt-token', storage_type='session'),
    dcc.Store(id='user-info', storage_type='session'),
    html.Div(id='page-content')
])


# ==================== CALLBACKS ====================

# Page routing based on authentication
@app.callback(
    Output('page-content', 'children'),
    [Input('url', 'pathname')],
    [State('jwt-token', 'data')]
)
def display_page(pathname, token):
    if token:
        return create_dashboard_page()
    return create_login_page()


# Login callback
@app.callback(
    [Output('jwt-token', 'data'),
     Output('user-info', 'data'),
     Output('login-message', 'children'),
     Output('url', 'pathname', allow_duplicate=True)],
    [Input('login-btn', 'n_clicks')],
    [State('login-username', 'value'),
     State('login-password', 'value')],
    prevent_initial_call=True
)
def handle_login(n_clicks, username, password):
    if not n_clicks:
        return dash.no_update, dash.no_update, dash.no_update, dash.no_update
    
    if not username or not password:
        return None, None, html.Span("⚠️ Please enter username and password", 
                                      style={'color': COLORS['warning']}), dash.no_update
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/auth/login",
            data={'username': username, 'password': password}
        )
        
        if response.status_code == 200:
            token_data = response.json()
            token = token_data['access_token']
            
            user_response = requests.get(
                f"{API_BASE_URL}/auth/me",
                headers={'Authorization': f'Bearer {token}'}
            )
            user_info = user_response.json() if user_response.status_code == 200 else {'username': username}
            
            return token, user_info, '', '/dashboard'
        else:
            error_msg = response.json().get('detail', 'Login failed')
            return None, None, html.Span(f"❌ {error_msg}", style={'color': COLORS['danger']}), dash.no_update
    except requests.exceptions.ConnectionError:
        return None, None, html.Span("❌ Cannot connect to API server", 
                                      style={'color': COLORS['danger']}), dash.no_update
    except Exception as e:
        return None, None, html.Span(f"❌ Error: {str(e)}", style={'color': COLORS['danger']}), dash.no_update


# Logout callback
@app.callback(
    [Output('jwt-token', 'data', allow_duplicate=True),
     Output('user-info', 'data', allow_duplicate=True),
     Output('url', 'pathname', allow_duplicate=True)],
    [Input('logout-btn', 'n_clicks')],
    prevent_initial_call=True
)
def handle_logout(n_clicks):
    if n_clicks:
        return None, None, '/'
    return dash.no_update, dash.no_update, dash.no_update


# Welcome user display
@app.callback(
    Output('welcome-user', 'children'),
    [Input('url', 'pathname')],
    [State('user-info', 'data')]
)
def update_welcome(pathname, user_info):
    if user_info:
        return f"👤 {user_info.get('username', 'User')} ({user_info.get('role', 'user')})"
    return ""


# Render CRUD form based on selected tab
@app.callback(
    Output('crud-form-content', 'children'),
    [Input('crud-tabs', 'value')]
)
def render_crud_form(tab):
    if tab == 'add-student':
        return html.Div([
            html.Div([
                html.Div([
                    html.Label("Roll Number *"),
                    dcc.Input(id='student-roll', type='text', placeholder='e.g., 2024CS001', style=input_style)
                ], style={'flex': 1, 'padding': '0 10px'}),
                html.Div([
                    html.Label("Name *"),
                    dcc.Input(id='student-name', type='text', placeholder='Full Name', style=input_style)
                ], style={'flex': 1, 'padding': '0 10px'})
            ], style={'display': 'flex'}),
            html.Div([
                html.Div([
                    html.Label("Email *"),
                    dcc.Input(id='student-email', type='email', placeholder='email@example.com', style=input_style)
                ], style={'flex': 1, 'padding': '0 10px'}),
                html.Div([
                    html.Label("Department *"),
                    dcc.Dropdown(id='student-department', options=[
                        {'label': 'Computer Science', 'value': 'Computer Science'},
                        {'label': 'Electronics', 'value': 'Electronics'},
                        {'label': 'Mechanical', 'value': 'Mechanical'},
                        {'label': 'Civil', 'value': 'Civil'},
                        {'label': 'Electrical', 'value': 'Electrical'}
                    ], placeholder='Select Department')
                ], style={'flex': 1, 'padding': '0 10px'})
            ], style={'display': 'flex'}),
            html.Div([
                html.Div([
                    html.Label("Semester *"),
                    dcc.Dropdown(id='student-semester', options=[{'label': f'Semester {i}', 'value': i} for i in range(1, 9)], placeholder='Select Semester')
                ], style={'flex': 1, 'padding': '0 10px'}),
                html.Div(style={'flex': 1, 'padding': '0 10px'})
            ], style={'display': 'flex'}),
            html.Div([
                html.Button('Add Student', id='add-student-btn', n_clicks=0, style={**button_style, 'backgroundColor': COLORS['success'], 'color': 'white'})
            ], style={'padding': '10px'}),
            html.Div(id='student-form-message', style={'padding': '10px'})
        ])
    
    elif tab == 'add-subject':
        return html.Div([
            html.Div([
                html.Div([
                    html.Label("Subject Name *"),
                    dcc.Input(id='subject-name', type='text', placeholder='e.g., Data Structures', style=input_style)
                ], style={'flex': 1, 'padding': '0 10px'}),
                html.Div([
                    html.Label("Subject Code *"),
                    dcc.Input(id='subject-code', type='text', placeholder='e.g., CS201', style=input_style)
                ], style={'flex': 1, 'padding': '0 10px'})
            ], style={'display': 'flex'}),
            html.Div([
                html.Div([
                    html.Label("Credits *"),
                    dcc.Dropdown(id='subject-credits', options=[{'label': f'{i} Credits', 'value': i} for i in range(1, 7)], placeholder='Select Credits')
                ], style={'flex': 1, 'padding': '0 10px'}),
                html.Div(style={'flex': 1, 'padding': '0 10px'})
            ], style={'display': 'flex'}),
            html.Div([
                html.Button('Add Subject', id='add-subject-btn', n_clicks=0, style={**button_style, 'backgroundColor': COLORS['success'], 'color': 'white'})
            ], style={'padding': '10px'}),
            html.Div(id='subject-form-message', style={'padding': '10px'})
        ])
    
    elif tab == 'add-grade':
        students_df = fetch_students_data()
        subjects_df = fetch_subjects_data()
        student_options = [{'label': f"{row['roll_number']} - {row['name']}", 'value': row['id']} for _, row in students_df.iterrows()] if not students_df.empty else []
        subject_options = [{'label': f"{row['code']} - {row['name']}", 'value': row['id']} for _, row in subjects_df.iterrows()] if not subjects_df.empty else []
        
        return html.Div([
            html.Div([
                html.Div([
                    html.Label("Student *"),
                    dcc.Dropdown(id='grade-student', options=student_options, placeholder='Select Student')
                ], style={'flex': 1, 'padding': '0 10px'}),
                html.Div([
                    html.Label("Subject *"),
                    dcc.Dropdown(id='grade-subject', options=subject_options, placeholder='Select Subject')
                ], style={'flex': 1, 'padding': '0 10px'})
            ], style={'display': 'flex'}),
            html.Div([
                html.Div([
                    html.Label("Grade (0-100) *"),
                    dcc.Input(id='grade-value', type='number', min=0, max=100, placeholder='Enter grade', style=input_style)
                ], style={'flex': 1, 'padding': '0 10px'}),
                html.Div([
                    html.Label("Semester *"),
                    dcc.Dropdown(id='grade-semester', options=[
                        {'label': 'Fall 2024', 'value': 'Fall 2024'},
                        {'label': 'Spring 2024', 'value': 'Spring 2024'},
                        {'label': 'Fall 2023', 'value': 'Fall 2023'},
                        {'label': 'Spring 2023', 'value': 'Spring 2023'}
                    ], placeholder='Select Semester')
                ], style={'flex': 1, 'padding': '0 10px'})
            ], style={'display': 'flex'}),
            html.Div([
                html.Div([
                    html.Label("Exam Type"),
                    dcc.Dropdown(id='grade-exam-type', options=[
                        {'label': 'Final', 'value': 'Final'},
                        {'label': 'Midterm', 'value': 'Midterm'},
                        {'label': 'Quiz', 'value': 'Quiz'},
                        {'label': 'Assignment', 'value': 'Assignment'}
                    ], value='Final')
                ], style={'flex': 1, 'padding': '0 10px'}),
                html.Div(style={'flex': 1, 'padding': '0 10px'})
            ], style={'display': 'flex'}),
            html.Div([
                html.Button('Add Grade', id='add-grade-btn', n_clicks=0, style={**button_style, 'backgroundColor': COLORS['success'], 'color': 'white'})
            ], style={'padding': '10px'}),
            html.Div(id='grade-form-message', style={'padding': '10px'})
        ])
    return html.Div()


# Add Student callback
@app.callback(
    Output('student-form-message', 'children'),
    [Input('add-student-btn', 'n_clicks')],
    [State('student-roll', 'value'), State('student-name', 'value'), State('student-email', 'value'),
     State('student-department', 'value'), State('student-semester', 'value'), State('jwt-token', 'data')],
    prevent_initial_call=True
)
def add_student(n_clicks, roll, name, email, department, semester, token):
    if not all([roll, name, email, department, semester]):
        return html.Span("⚠️ Please fill all required fields", style={'color': COLORS['warning']})
    try:
        headers = {'Authorization': f'Bearer {token}'} if token else {}
        response = requests.post(f"{API_BASE_URL}/students/", json={
            'roll_number': roll, 'name': name, 'email': email, 'department': department, 'semester': semester
        }, headers=headers)
        if response.status_code == 201:
            return html.Span(f"✅ Student '{name}' added successfully!", style={'color': COLORS['success']})
        return html.Span(f"❌ {response.json().get('detail', 'Failed')}", style={'color': COLORS['danger']})
    except Exception as e:
        return html.Span(f"❌ Error: {str(e)}", style={'color': COLORS['danger']})


# Add Subject callback
@app.callback(
    Output('subject-form-message', 'children'),
    [Input('add-subject-btn', 'n_clicks')],
    [State('subject-name', 'value'), State('subject-code', 'value'), State('subject-credits', 'value'), State('jwt-token', 'data')],
    prevent_initial_call=True
)
def add_subject(n_clicks, name, code, credits, token):
    if not all([name, code, credits]):
        return html.Span("⚠️ Please fill all required fields", style={'color': COLORS['warning']})
    try:
        headers = {'Authorization': f'Bearer {token}'} if token else {}
        response = requests.post(f"{API_BASE_URL}/subjects/", json={'name': name, 'code': code, 'credits': credits}, headers=headers)
        if response.status_code == 201:
            return html.Span(f"✅ Subject '{name}' added successfully!", style={'color': COLORS['success']})
        return html.Span(f"❌ {response.json().get('detail', 'Failed')}", style={'color': COLORS['danger']})
    except Exception as e:
        return html.Span(f"❌ Error: {str(e)}", style={'color': COLORS['danger']})


# Add Grade callback
@app.callback(
    Output('grade-form-message', 'children'),
    [Input('add-grade-btn', 'n_clicks')],
    [State('grade-student', 'value'), State('grade-subject', 'value'), State('grade-value', 'value'),
     State('grade-semester', 'value'), State('grade-exam-type', 'value'), State('jwt-token', 'data')],
    prevent_initial_call=True
)
def add_grade(n_clicks, student_id, subject_id, grade, semester, exam_type, token):
    if not all([student_id, subject_id, grade is not None, semester]):
        return html.Span("⚠️ Please fill all required fields", style={'color': COLORS['warning']})
    try:
        headers = {'Authorization': f'Bearer {token}'} if token else {}
        response = requests.post(f"{API_BASE_URL}/grades/", json={
            'student_id': student_id, 'subject_id': subject_id, 'grade': float(grade), 'semester': semester, 'exam_type': exam_type or 'Final'
        }, headers=headers)
        if response.status_code == 201:
            return html.Span("✅ Grade added successfully!", style={'color': COLORS['success']})
        return html.Span(f"❌ {response.json().get('detail', 'Failed')}", style={'color': COLORS['danger']})
    except Exception as e:
        return html.Span(f"❌ Error: {str(e)}", style={'color': COLORS['danger']})


# Update filter dropdowns
@app.callback(
    [Output('department-filter', 'options'), Output('semester-filter', 'options')],
    Input('interval-component', 'n_intervals')
)
def update_filter_options(n):
    try:
        students_df = fetch_students_data()
        grades_df = fetch_grades_data()
        dept_options = [{'label': d, 'value': d} for d in sorted(students_df['department'].unique())] if not students_df.empty else []
        semester_options = [{'label': s, 'value': s} for s in sorted(grades_df['semester'].unique())] if not grades_df.empty else []
        return dept_options, semester_options
    except:
        return [], []


# Main dashboard update callback
@app.callback(
    [Output('total-students', 'children'), Output('average-cgpa', 'children'), Output('pass-rate', 'children'),
     Output('total-subjects', 'children'), Output('subject-average-chart', 'figure'), Output('grade-distribution-chart', 'figure'),
     Output('semester-trend-chart', 'figure'), Output('department-comparison-chart', 'figure'), Output('cgpa-distribution-chart', 'figure'),
     Output('top-performers-table', 'children'), Output('last-updated', 'children')],
    [Input('interval-component', 'n_intervals'), Input('department-filter', 'value'), Input('semester-filter', 'value')]
)
def update_dashboard(n, selected_department, selected_semester):
    try:
        students_df = fetch_students_data()
        subjects_df = fetch_subjects_data()
        grades_df = fetch_grades_data()
        
        filtered_students = students_df.copy()
        filtered_grades = grades_df.copy()
        
        if selected_department:
            filtered_students = filtered_students[filtered_students['department'] == selected_department]
            filtered_grades = filtered_grades[filtered_grades['department'] == selected_department]
        if selected_semester:
            filtered_grades = filtered_grades[filtered_grades['semester'] == selected_semester]
        
        total_students = len(filtered_students)
        total_subjects = len(subjects_df)
        avg_cgpa = filtered_students['cgpa'].mean() if not filtered_students.empty else 0
        pass_rate = (len(filtered_grades[filtered_grades['grade'] >= 60]) / len(filtered_grades) * 100) if not filtered_grades.empty else 0
        
        # Subject average chart
        if not grades_df.empty:
            subject_avg = grades_df.groupby('subject_name')['grade'].mean().reset_index().sort_values('grade', ascending=True)
            subject_fig = px.bar(subject_avg, x='grade', y='subject_name', orientation='h', title='📊 Average Grades by Subject',
                                color='grade', color_continuous_scale='Blues')
            subject_fig.update_layout(showlegend=False, plot_bgcolor='white', paper_bgcolor='white')
        else:
            subject_fig = create_empty_figure("No data")
        
        # Grade distribution chart
        if not filtered_grades.empty:
            grade_dist = filtered_grades['letter_grade'].value_counts().reset_index()
            grade_dist.columns = ['letter_grade', 'count']
            dist_fig = px.pie(grade_dist, values='count', names='letter_grade', title='📈 Grade Distribution',
                             color='letter_grade', color_discrete_map={'A': '#2ecc71', 'B': '#3498db', 'C': '#f39c12', 'D': '#e67e22', 'F': '#e74c3c'}, hole=0.4)
            dist_fig.update_layout(paper_bgcolor='white')
        else:
            dist_fig = create_empty_figure("No data")
        
        # Semester trend chart
        if not grades_df.empty:
            semester_trend = grades_df.groupby('semester')['grade'].mean().reset_index()
            trend_fig = px.line(semester_trend, x='semester', y='grade', title='📅 Performance Trend', markers=True)
            trend_fig.update_traces(line_color=COLORS['primary'], marker_size=10)
            trend_fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
        else:
            trend_fig = create_empty_figure("No data")
        
        # Department comparison chart
        if not students_df.empty:
            dept_stats = students_df.groupby('department').agg({'cgpa': 'mean', 'id': 'count'}).reset_index()
            dept_stats.columns = ['department', 'avg_cgpa', 'student_count']
            dept_fig = px.bar(dept_stats, x='department', y='avg_cgpa', title='🏛️ Average CGPA by Department',
                             color='avg_cgpa', color_continuous_scale='Greens', text='student_count')
            dept_fig.update_traces(texttemplate='%{text} students', textposition='outside')
            dept_fig.update_layout(showlegend=False, plot_bgcolor='white', paper_bgcolor='white')
        else:
            dept_fig = create_empty_figure("No data")
        
        # CGPA distribution chart
        if not filtered_students.empty:
            cgpa_fig = px.histogram(filtered_students, x='cgpa', nbins=20, title='📊 CGPA Distribution', color_discrete_sequence=[COLORS['info']])
            cgpa_fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', bargap=0.1)
        else:
            cgpa_fig = create_empty_figure("No data")
        
        # Top performers table
        if not filtered_students.empty:
            top_students = filtered_students.nlargest(10, 'cgpa')[['roll_number', 'name', 'department', 'semester', 'cgpa']].copy()
            top_students['rank'] = range(1, len(top_students) + 1)
            top_students = top_students[['rank', 'roll_number', 'name', 'department', 'semester', 'cgpa']]
            top_table = dash_table.DataTable(
                data=top_students.to_dict('records'),
                columns=[{'name': c.replace('_', ' ').title(), 'id': c} for c in top_students.columns],
                style_table={'overflowX': 'auto'},
                style_cell={'textAlign': 'left', 'padding': '12px'},
                style_header={'backgroundColor': COLORS['primary'], 'color': 'white', 'fontWeight': 'bold'},
                style_data_conditional=[
                    {'if': {'row_index': 'odd'}, 'backgroundColor': '#f9f9f9'},
                    {'if': {'filter_query': '{rank} = 1'}, 'backgroundColor': '#fff3cd'},
                    {'if': {'filter_query': '{rank} = 2'}, 'backgroundColor': '#e8e8e8'},
                    {'if': {'filter_query': '{rank} = 3'}, 'backgroundColor': '#ffe4c4'}
                ]
            )
        else:
            top_table = html.P("No data", style={'textAlign': 'center', 'color': '#7f8c8d'})
        
        timestamp = f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Auto-refresh: 5s"
        return (str(total_students), f"{avg_cgpa:.2f}", f"{pass_rate:.1f}%", str(total_subjects),
                subject_fig, dist_fig, trend_fig, dept_fig, cgpa_fig, top_table, timestamp)
    except Exception as e:
        print(f"Error: {e}")
        empty = create_empty_figure("Error")
        return ('0', '0.00', '0%', '0', empty, empty, empty, empty, empty, html.P("Error"), f"Error: {datetime.now()}")


def create_empty_figure(message):
    fig = go.Figure()
    fig.add_annotation(text=message, xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False, font=dict(size=14, color='#7f8c8d'))
    fig.update_layout(plot_bgcolor='white', paper_bgcolor='white', xaxis={'visible': False}, yaxis={'visible': False})
    return fig


if __name__ == '__main__':
    print("=" * 50)
    print("Student Performance Dashboard")
    print("=" * 50)
    print("Dashboard: http://127.0.0.1:8050")
    print("API: http://127.0.0.1:8000")
    print("Login: admin/admin123 or faculty/faculty123")
    print("=" * 50)
    app.run(debug=True, host='127.0.0.1', port=8050)
