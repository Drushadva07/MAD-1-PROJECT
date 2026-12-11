Examination Management Portal (EMP)
1. Project Overview
The Examination Management Portal (EMP) is a web-based application
developed for managing examination activities in an educational
institution. It provides separate access for Admins, Examiners, and
Students through role-based authentication.

The application is built using Flask, Jinja2, HTML, CSS, Bootstrap, and
SQLite.
2. Main Features
Admin
- Log in through the pre-configured administrator account.
- Approve or reject examiner registrations.
- Add and manage courses.
- Create and manage examinations.
- Assign approved examiners to examinations.
- Configure examination slot-creation and booking periods.
- Create and manage evaluation rubrics.
- View student bookings and reschedule eligible bookings.
Examiner
- Register for an examiner account.
- Log in after the Admin approves the account.
- View assigned examinations.
- Create examination slots during the configured slot-creation period.
- View students booked into a slot.
- Evaluate students using the examination rubric and submit marks and
  feedback.
Student
- Register and log in to the portal.
- View available examinations and their details.
- View available slots and book a slot.
- View active bookings and cancel eligible bookings.
- View examination results and feedback after evaluation.
- Update profile information.
3. Technologies Used
  Technology          Purpose
  Python              Application programming
Flask               Web application framework
Flask-SQLAlchemy    Database operations and ORM
SQLite              Database
Flask-Login         User authentication and session management
Werkzeug Security   Password hashing and verification
Jinja2              Server-side HTML templating
HTML5               Page structure
CSS3                Styling
Bootstrap 5.3.3     Responsive user interface
Bootstrap Icons     Interface icons
4. Project Structure
The main project files and folders are organised as follows:
Examination_Management_Portal/
│
├── app.py
├── requirements.txt
├── README.md
│
├── templates/
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── ... other HTML templates
│
├── static/
│   └── ... static assets, if used
│
└── instance/
    └── emp.db
The database is created and managed by the application. The exact
database location depends on the SQLite configuration in app.py.
5. Prerequisites
Make sure the following are installed:
- Python 3
- pip (Python package installer)
- A web browser
6. Installation and Setup
1. Open a terminal in the project folder.
2. (Optional but recommended) Create and activate a virtual
   environment:
   Windows:
   python -m venv venv
   .\venv\Scripts\activate
3. Install the required Python packages:
   pip install -r requirements.txt
If a requirements.txt file is not present, install the dependencies
used by the application:
pip install Flask Flask-SQLAlchemy Flask-Login
7. Running the Application
From the project folder, run:
python app.py
After the Flask development server starts, open the following address in
your browser:
http://127.0.0.1:5000
To stop the server, press Ctrl + C in the terminal.
8. Default Admin Account
The application includes a pre-configured administrator account:
- Email: admin@emp.com
- Password: Admin@123
Use this account to access the Admin features and approve examiner
registrations.

Important: These are the project's configured demonstration
credentials. Change the password before using the application in any
real deployment.
9. Important Notes
- Students can register and use their accounts after registration.
- Examiner accounts require Admin approval before the examiner can log
  in.
- Examiners can manage slots and evaluate students only for
  examinations assigned to them.
- Slot creation and booking are subject to the time periods configured
  for the examination.
- Students can view marks and feedback after the examiner submits the
  evaluation.
- This project is intended to run locally as an academic demonstration
  application.
10. Project Information
- Project: MAD 1 Project
- Title: Examination Management Portal
- Programme: IIT Madras BS Degree -- Diploma in Data Science
- Roll Number: 24F3003465