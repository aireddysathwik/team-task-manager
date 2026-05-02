Team Task Manager (Full-Stack)
------------------------------

A lightweight, full-stack web application built to manage projects and track tasks with role-based access control. This project was developed as a technical assignment and deployed live using Railway.

Key Features
------------
- Authentication: Secure user signup and login using JWT (JSON Web Tokens).
- Role-Based Access Control (RBAC):
  * Admins can create new projects and manage tasks.
  * Members can view project details and update their task statuses (To Do -> In Progress -> Done).
- Project Management: Organize tasks logically under specific projects.
- Dynamic Dashboard: A clean, responsive user interface built with Bootstrap and Vanilla JavaScript fetch API.

Tech Stack
----------
- Backend: Python, Flask
- Database: SQLite (Local Development) / PostgreSQL (Production)
- ORM: Flask-SQLAlchemy
- Security: PyJWT for stateless authentication, Werkzeug for password hashing
- Frontend: HTML5, CSS3, Vanilla JavaScript, Bootstrap 5
- Deployment: Railway (served via Gunicorn)

Local Setup Instructions
------------------------
1. Clone the repository: 
   git clone https://github.com/aireddy_sathwik/team-task-manager.git

2. Set up a virtual environment: 
   python -m venv venv

3. Activate the virtual environment:
   Windows: venv\Scripts\activate
   Mac/Linux: source venv/bin/activate

4. Install dependencies: 
   pip install -r requirements.txt

5. Run the application: 
   python app.py
   (The application will automatically create the local SQLite database. Open your browser and navigate to http://127.0.0.1:5000)

Deployment Details
------------------
This application is deployed using Railway. It utilizes a provisioned PostgreSQL database plugin. Environment variables (SECRET_KEY and DATABASE_URL) are securely stored in the Railway project dashboard, and the application is served using gunicorn as specified in the Procfile.
