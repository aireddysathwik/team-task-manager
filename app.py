from flask import Flask, request, jsonify, render_template, redirect, url_for
from models import db, User, Project, Task
import os
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
from functools import wraps

app = Flask(__name__)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///taskmanager.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-super-secret-key-change-later'

# Initialize Database
db.init_app(app)

with app.app_context():
    db.create_all()

# --- Security Middleware (Role-Based Access) ---
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        # Check if token is in the headers
        if 'Authorization' in request.headers:
            parts = request.headers['Authorization'].split()
            if len(parts) == 2 and parts[0] == 'Bearer':
                token = parts[1]
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        try:
            # Decode token to get user info
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user = User.query.get(data['user_id'])
        except Exception as e:
            return jsonify({'message': 'Token is invalid!'}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated

# --- HTML Routes ---
@app.route('/')
def home():
    # Automatically redirect to the login page
    return redirect(url_for('login_page'))

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/dashboard')
def dashboard_page():
    return render_template('dashboard.html')

# --- Authentication APIs ---
@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.get_json()
    
    # Check if user already exists
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'User already exists!'}), 400

    # Hash the password for security
    hashed_password = generate_password_hash(data['password'], method='pbkdf2:sha256')
    role = data.get('role', 'Member') # Default to Member
    
    new_user = User(name=data['name'], email=data['email'], password_hash=hashed_password, role=role)
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({'message': 'User registered successfully!'}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    
    # Verify user and password
    if not user or not check_password_hash(user.password_hash, data['password']):
        return jsonify({'message': 'Login failed! Check email and password.'}), 401
        
    # Generate JWT Token valid for 24 hours
    token = jwt.encode({
        'user_id': user.id,
        'role': user.role,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, app.config['SECRET_KEY'], algorithm="HS256")
    
    return jsonify({'token': token, 'role': user.role, 'name': user.name})

# --- Project APIs ---
@app.route('/api/projects', methods=['GET', 'POST'])
@token_required
def manage_projects(current_user):
    if request.method == 'POST':
        # Role-based Access Control: Only Admins can create projects
        if current_user.role != 'Admin':
            return jsonify({'message': 'Access denied. Only Admins can create projects.'}), 403
        
        data = request.get_json()
        new_project = Project(name=data['name'], description=data.get('description', ''), created_by=current_user.id)
        db.session.add(new_project)
        db.session.commit()
        return jsonify({'message': 'Project created successfully!'}), 201

    # GET request: Return all projects
    projects = Project.query.all()
    output = [{'id': p.id, 'name': p.name, 'description': p.description} for p in projects]
    return jsonify({'projects': output}), 200

# --- Task APIs ---
@app.route('/api/tasks', methods=['GET', 'POST'])
@token_required
def manage_tasks(current_user):
    if request.method == 'POST':
        data = request.get_json()
        new_task = Task(
            title=data['title'], 
            description=data.get('description', ''),
            project_id=data['project_id'],
            assigned_to=current_user.id # Assigning to the creator for simplicity
        )
        db.session.add(new_task)
        db.session.commit()
        return jsonify({'message': 'Task created successfully!'}), 201

    # GET request: Return all tasks
    tasks = Task.query.all()
    output = [{'id': t.id, 'title': t.title, 'status': t.status, 'project_id': t.project_id, 'assigned_to': t.assigned_to} for t in tasks]
    return jsonify({'tasks': output}), 200

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
@token_required
def update_task(current_user, task_id):
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'message': 'Task not found!'}), 404
        
    data = request.get_json()
    if 'status' in data:
        task.status = data['status']
        db.session.commit()
        return jsonify({'message': 'Task status updated!'}), 200
    return jsonify({'message': 'Invalid request'}), 400

if __name__ == '__main__':
    app.run(debug=True)