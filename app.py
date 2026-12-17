
from flask import Flask, render_template_string, request, redirect, url_for,session
import sqlite3
import smtplib
from email.message import EmailMessage
import os
from dotenv import load_dotenv

load_dotenv(override=True)
print("Gmail account:", os.getenv("GMAIL_USER"))
print("App password loaded:",
      bool(os.getenv("GMAIL_APP_PASSWORD")))
print("Password length:",
      len(os.getenv("GMAIL_APP_PASSWORD", "").replace(" ", "")))

def test_gmail_connection():
    try:
        user = os.getenv("GMAIL_USER", "").strip()
        password = os.getenv("GMAIL_APP_PASSWORD", "").replace(" ", "")

        with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.ehlo()
            smtp.login(user, password)

        print("SUCCESS: Gmail login working!")

    except Exception as e:
        print("GMAIL LOGIN ERROR:", type(e).__name__, str(e))


test_gmail_connection()


app = Flask(__name__)

app = Flask(__name__)
#welcome page 

app.secret_key = "college_management_secret_2026"

COLLEGE_PASSWORD = "College@123"

# DATABASE CONNECTION
def get_db_connection():
    conn = sqlite3.connect('college.db')
    conn.row_factory = sqlite3.Row
    return conn


# CREATE DATABASE TABLE
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            mobile TEXT NOT NULL,
            gender TEXT NOT NULL,
            department TEXT NOT NULL
        )
    """)
# CREATE FACULTY TABLE
    conn.execute("""
        CREATE TABLE IF NOT EXISTS faculty (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            faculty_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            mobile TEXT NOT NULL,
            gender TEXT NOT NULL,
            department TEXT NOT NULL,
            designation TEXT NOT NULL
        )
    """)

    # CREATE COURSES TABLE
    conn.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id TEXT UNIQUE NOT NULL,
            course_name TEXT NOT NULL,
            department TEXT NOT NULL,
            duration TEXT NOT NULL,
            fees TEXT NOT NULL,
            description TEXT
        )
    """)

    # CREATE EVENT REGISTRATIONS TABLE
    conn.execute("""
        CREATE TABLE IF NOT EXISTS event_registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_name TEXT NOT NULL,
            student_name TEXT NOT NULL,
            student_id TEXT NOT NULL,
            email TEXT NOT NULL,
            mobile TEXT NOT NULL,
            gender TEXT NOT NULL,
            department TEXT NOT NULL,
            event_details TEXT NOT NULL,
            participant_count INTEGER NOT NULL
            
        )
    """)

    # ADD MISSING COLUMN TO OLD DATABASE
    columns = [
        row["name"] for row in
        conn.execute("PRAGMA table_info(event_registrations)")
    ]

    if "department" not in columns:
        conn.execute(
            "ALTER TABLE event_registrations ADD COLUMN department TEXT"
        )



    conn.commit()
    conn.close()

# WELCOME PAGE WITH PASSWORD AUTHENTICATION

@app.route('/', methods=['GET', 'POST'])
def welcome():

    error = ""

    if request.method == 'POST':

        password = request.form.get('password')

        if password == COLLEGE_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('home'))


        else:
            error = "Incorrect Password! Please Try Again."

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Welcome - College Management</title>

        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                min-height: 100vh;
                background: linear-gradient(
                    135deg, #ff69b4, #667eea, #00c6ff
                );
                display: flex;
                justify-content: center;
                align-items: center;
                overflow: hidden;
            }

            .welcome-box {
                background: rgba(255,255,255,0.95);
                width: 430px;
                padding: 45px 35px;
                border-radius: 25px;
                text-align: center;
                box-shadow: 0 15px 45px #0004;
                animation: appear 1.2s ease;
                position: relative;
                z-index: 2;
            }

            @keyframes appear {
                from {
                    opacity: 0;
                    transform: scale(0.7);
                }
                to {
                    opacity: 1;
                    transform: scale(1);
                }
            }

            .logo {
                font-size: 65px;
                margin-bottom: 15px;
            }

            h1 {
                color: #5544bb;
                font-size: 29px;
                margin-bottom: 12px;
            }

            .subtitle {
                color: #ff4f9a;
                font-weight: bold;
                margin-bottom: 25px;
            }

            .welcome-text {
                color: #555;
                line-height: 1.7;
                margin-bottom: 25px;
            }

            input {
                width: 100%;
                padding: 15px;
                border: 2px solid #aaaaff;
                border-radius: 10px;
                font-size: 16px;
                margin-bottom: 20px;
                outline: none;
            }

            input:focus {
                border-color: #ff69b4;
            }

            button {
                width: 100%;
                padding: 15px;
                border: none;
                border-radius: 30px;
                background: linear-gradient(
                    90deg, #ff69b4, #667eea
                );
                color: white;
                font-size: 17px;
                font-weight: bold;
                cursor: pointer;
                transition: 0.3s;
            }

            button:hover {
                transform: scale(1.05);
                box-shadow: 0 7px 20px #ff69b488;
            }

            .error {
                color: red;
                margin-bottom: 15px;
                font-weight: bold;
            }

            .footer {
                margin-top: 25px;
                color: #777;
                font-size: 13px;
            }

            .door-left, .door-right {
                position: fixed;
                top: 0;
                width: 50%;
                height: 100%;
                z-index: 5;
                pointer-events: none;
            }

            .door-left {
                left: 0;
                background: linear-gradient(135deg,#ff69b4,#667eea);
                animation: openLeft 1.5s forwards;
            }

            .door-right {
                right: 0;
                background: linear-gradient(135deg,#667eea,#00c6ff);
                animation: openRight 1.5s forwards;
            }

            @keyframes openLeft {
                to { transform: translateX(-100%); }
            }

            @keyframes openRight {
                to { transform: translateX(100%); }
            }

            @media(max-width:500px) {
                .welcome-box {
                    width: 90%;
                    padding: 30px 20px;
                }
            }
        </style>
    </head>

    <body>

        <div class="door-left"></div>
        <div class="door-right"></div>

        <div class="welcome-box">

            <div class="logo">🎓</div>

            <h1>Welcome to Our College</h1>

            <p class="subtitle">
                College Management System
            </p>

            <p class="welcome-text">
                Smart Education | Smart Management
                <br>
                Please enter your password to continue.
            </p>

            {% if error %}
                <p class="error">{{ error }}</p>
            {% endif %}

            <form method="POST">

                <input
                    type="password"
                    name="password"
                    placeholder="🔒 Enter Your Password"
                    required
                >

                <button type="submit">
                    🚀 Enter College Portal
                </button>

            </form>

            <div class="footer">
                © 2026 College Management System
            </div>

        </div>

    </body>
    </html>
    """, error=error)


# PROTECT ALL COLLEGE PAGES
@app.before_request
def protect_pages():

    if request.endpoint == 'welcome':
        return None

    if not session.get('logged_in'):
        return redirect(url_for('welcome'))


# LOGOUT
@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('welcome'))


# Event PAGE

@app.route('/home')
def home():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>College Events</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: Arial;
                background: linear-gradient(135deg,
                    #ede9fe, #fce7f3, #dbeafe);
                min-height: 100vh;
            }

            nav {
                background: linear-gradient(90deg,
                    #7c3aed, #ec4899, #0ea5e9);
                padding: 20px;
                text-align: center;
            }

            nav a {
                color: white;
                text-decoration: none;
                margin: 15px;
                font-weight: bold;
            }

            h1 {
                text-align: center;
                color: #7c3aed;
                margin: 30px;
                font-size: 35px;
            }

            .slider {
                width: 85%;
                margin: auto;
                overflow: hidden;
                border-radius: 20px;
                background: linear-gradient(90deg,
                    #7c3aed, #ec4899, #0ea5e9);
                color: white;
                padding: 55px 20px;
                text-align: center;
            }

            .slide {
                display: none;
            }

            .slide.active {
                display: block;
            }

            .slide h2 {
                font-size: 35px;
                margin-bottom: 15px;
            }

            .slide p {
                font-size: 18px;
            }

            .container {
                display: grid;
                grid-template-columns:
                    repeat(auto-fit, minmax(230px, 1fr));
                gap: 25px;
                padding: 35px;
            }

            .card {
                background: white;
                padding: 25px;
                border-radius: 18px;
                text-align: center;
                box-shadow: 0 5px 18px #9995;
                transition: 0.3s;
            }

            .card:hover {
                transform: translateY(-10px);
            }

            .card h2 {
                margin: 15px;
                color: #7c3aed;
            }

            .card p {
                color: #555;
            }

            .card button {
                margin-top: 20px;
                padding: 12px 25px;
                background: linear-gradient(90deg,
                    #ec4899, #7c3aed);
                color: white;
                border: none;
                border-radius: 25px;
                cursor: pointer;
            }
        </style>
    </head>

    <body>

    <h1>🎉 College Events & Celebrations 🎉</h1>

    <div class="slider">

        <div class="slide active">
            <h2>🎭 Annual College Fest</h2>
            <p>Celebrate Talent, Culture and Creativity!</p>
        </div>

        <div class="slide">
            <h2>💻 Technical Hackathon</h2>
            <p>Show Your Coding Skills and Innovation!</p>
        </div>

        <div class="slide">
            <h2>🏆 Sports Meet</h2>
            <p>Play Together and Win Together!</p>
        </div>

        <div class="slide">
            <h2>🎤 Guest Lectures</h2>
            <p>Learn From Industry Experts!</p>
        </div>

        <div class="slide">
            <h2>🎓 Freshers Day</h2>
            <p>Welcome New Beginnings!</p>
        </div>

    </div>
   
<div class="container">
<div class="card" onclick="location.href='/register_event?event=Annual%20Day'" style="cursor:pointer;">
        <h2>Annual Day</h2>
        <p>Cultural performances and celebrations.</p>
        <button type="button">Open For Register</button>
    </div>

<div class="card" onclick="location.href='/register_event?event=Technical%20Fest'" style="cursor:pointer;">     
   <h2>Technical Fest</h2>
        <p>Technical competitions and coding.</p>
        <button type="button">Open For Register</button>
    </div>

<div class="card" onclick="location.href='/register_event?event=Sports%20Day'" style="cursor:pointer;">
        <h2>Sports Day</h2>
        <p>Indoor and outdoor sports activities.</p>
        <button type="button">Open For Register</button>
    </div>

<div class="card" onclick="location.href='/register_event?event=Guest%20Lecture'" style="cursor:pointer;">
        <h2>Guest Lecture</h2>
        <p>Expert sessions and career guidance.</p>
        <button type="button">Open For Register</button>
    </div>

<div class="card" onclick="location.href='/register_event?event=Freshers%20Day'" style="cursor:pointer;">
        <h2>Freshers Day</h2>
        <p>Welcome celebration for new students.</p>
        <button type="button">Open For Register</button>
    </div>

<div class="card" onclick="location.href='/register_event?event=Farewell%20Party'" style="cursor:pointer;">
        <h2>Farewell Party</h2>
        <p>Memorable moments and celebrations.</p>
        <button type="button">Open For Register</button>
    </div>

</div>
    <script>
        let currentSlide = 0;
        let slides = document.querySelectorAll(".slide");

        function showSlide() {
            slides.forEach(slide =>
                slide.classList.remove("active")
            );

            slides[currentSlide].classList.add("active");

            currentSlide = (currentSlide + 1) % slides.length;
        }

        setInterval(showSlide, 3000);
    </script>

    </body>
    </html>
    """)

@app.route('/events')
def events():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>College Management System</title>

        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #b9e5ff, #f7c9ed, #d9c5ff);
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                color: #25234a;
            }

            /* HEADER */
            header {
                background: linear-gradient(110deg, #1689f5, #7544d8, #ec35a5);
                padding: 35px 20px;
                text-align: center;
                color: white;
            }

            header h1 {
                color: white;
                font-size: 36px;
                margin-bottom: 10px;
            }

            header p {
                font-size: 18px;
            }

            /* NAVIGATION */
            nav {
                background: linear-gradient(90deg, #252b83, #742caa, #d52b96);
                padding: 18px;
                text-align: center;
                display: flex;
                justify-content: center;
                align-items: center;
                flex-wrap: wrap;
                gap: 12px;
            }

            nav a {
                color: white;
                text-decoration: none;
                padding: 12px 22px;
                border-radius: 25px;
                font-weight: bold;
                transition: 0.3s;
            }

            nav a:hover {
                background: #ff3da5;
                transform: translateY(-3px);
            }

            /* CARDS SECTION */
            .cards {
                flex: 1;
                width: 100%;
                max-width: 1250px;
                margin: 0 auto;
                padding: 55px 25px;
                display: flex;
                justify-content: center;
                align-items: center;
                flex-wrap: wrap;
                gap: 28px;
            }

            .card-link {
                text-decoration: none;
                display: block;
                width: 250px;
            }

            /* CARD DESIGN */
            .card {
                background: white;
                color: #333;
                width: 100%;
                min-height: 230px;
                padding: 30px 22px;
                border-radius: 22px;
                text-align: center;
                box-shadow: 0 8px 25px rgba(65, 60, 130, 0.18);
                transition: 0.3s;
                border-bottom: 6px solid #1689f5;
                cursor: pointer;
            }

            .card-link:nth-child(2) .card {
                border-bottom-color: #f23caa;
            }

            .card-link:nth-child(3) .card {
                border-bottom-color: #19b98c;
            }

            .card-link:nth-child(4) .card {
                border-bottom-color: #8a45e8;
            }

            .card:hover {
                transform: translateY(-12px);
                box-shadow: 0 15px 30px rgba(80, 50, 150, 0.25);
            }

            .card h1 {
                font-size: 48px;
                margin-bottom: 15px;
            }

            .card h3 {
                margin: 15px 0;
                color: #256de0;
                font-size: 23px;
            }

            .card-link:nth-child(2) h3 {
                color: #e52b9b;
            }

            .card-link:nth-child(3) h3 {
                color: #079b78;
            }

            .card-link:nth-child(4) h3 {
                color: #8541d6;
            }

            .card p {
                color: #666;
                font-size: 16px;
                line-height: 1.6;
            }

            /* FOOTER */
            footer {
                width: 100%;
                text-align: center;
                padding: 25px 15px;
                margin-top: auto;
                background: linear-gradient(90deg, #24266f, #6734a4, #c72b91);
                color: white;
                font-size: 16px;
            }

            /* MOBILE RESPONSIVE */
            @media(max-width: 600px) {

                header h1 {
                    font-size: 25px;
                }

                nav {
                    gap: 5px;
                }

                nav a {
                    padding: 10px 12px;
                }

                .cards {
                    padding: 30px 15px;
                    gap: 20px;
                }

                .card-link {
                    width: 100%;
                    max-width: 320px;
                }

                footer {
                    font-size: 13px;
                }
            }
        </style>
    </head>

    <body>

        <header>
            <h1>College Management System</h1>
            <p>Smart Education | Smart Management</p>
        </header>

        <nav>
            <a href="/home"> Home</a>
            <a href="/students"> Students</a>
            <a href="/faculty">Faculty</a>
            <a href="/contact"> Contact</a>
            <a href="/events"> Events</a>
        </nav>

        <section class="cards">

            <a href="/students" class="card-link">
                <div class="card">
                    <h3>Students</h3>
                    <p>Manage student information and records.</p>
                </div>
            </a>

            <a href="/faculty" class="card-link">
                <div class="card">
                    <h3>Faculty</h3>
                    <p>Manage faculty details and profiles.</p>
                </div>
            </a>

            <a href="/reports" class="card-link">
                <div class="card">
                    <h3>Reports</h3>
                    <p>View academic reports and details.</p>
                </div>
            </a>

        </section>
        <footer>
            <p>© 2026 College Management System |
            Developed using Python Flask</p>
        </footer>

    </body>
    </html>
    """)

# STUDENT REGISTRATION AND STUDENT LIST
@app.route('/students', methods=['GET', 'POST'])
def students():

    message = ""

    if request.method == 'POST':


        student_id = request.form['student_id'].strip()
        name = request.form['name'].strip()
        email = request.form['email'].strip()
        mobile = request.form['mobile'].strip()
        gender = request.form['gender']
        department = request.form['department'].strip()

        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO students
                (student_id, name, email, mobile, gender, department)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (student_id, name, email, mobile, gender, department))

            conn.commit()
            conn.close()

            return redirect(url_for('students', saved=1))


        except sqlite3.IntegrityError:
            conn.close()
            message = "Student ID already exists! Please enter another ID."

    conn = get_db_connection()
    student_list = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()
    conn.close()

    if request.args.get('saved') == '1':
        message = "Student details saved successfully!"

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Student Management</title>

        <style>
            * {
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea, #764ba2);
                min-height: 100vh;
                padding: 30px 15px;
            }

            .box {
                background: white;
                color: #333;
                max-width: 550px;
                margin: 20px auto;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 8px 20px #0003;
            }

            h1, h2 {
                color: #5a4fcf;
                text-align: center;
                margin-bottom: 20px;
            }

            input, select {
                width: 100%;
                padding: 13px;
                margin: 9px 0;
                border: 1px solid #ccc;
                border-radius: 7px;
            }

            button {
                width: 100%;
                background: #5a4fcf;
                color: white;
                padding: 14px;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                font-size: 16px;
                margin-top: 15px;
            }

            button:hover {
                background: #06a88b;
            }

            .back {
                display: block;
                text-align: center;
                margin-top: 20px;
                color: #5a4fcf;
                text-decoration: none;
                font-weight: bold;
            }

            .message {
                text-align: center;
                color: green;
                font-weight: bold;
                margin-bottom: 15px;
            }

            .error {
                color: red;
            }

            .table-box {
                background: white;
                max-width: 1100px;
                margin: 25px auto;
                padding: 20px;
                border-radius: 15px;
                overflow-x: auto;
            }

            table {
                width: 100%;
                border-collapse: collapse;
                color: #333;
            }

            th, td {
                padding: 12px;
                border: 1px solid #ddd;
                text-align: left;
            }

            th {
                background: #5a4fcf;
                color: white;
            }

            tr:nth-child(even) {
                background: #f2f2f2;
            }
        </style>
    </head>

    <body>

        <div class="box">

            <h1>🎓 Student Registration</h1>

            {% if message %}
                <p class="message {% if 'already exists' in message %}error{% endif %}">
                    {{ message }}
                </p>
            {% endif %}

            <form method="POST">

                <input type="text"
                       name="student_id"
                       placeholder="Student ID"
                       required>

                <input type="text"
                       name="name"
                       placeholder="Student Name"
                       required>

                <input type="email"
                       name="email"
                       placeholder="Email Address"
                       required>

                <input type="tel"
                       name="mobile"
                       placeholder="Mobile Number"
                       required>

                <select name="gender" required>
                    <option value="">Select Gender</option>
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                    <option value="Other">Other</option>
                </select>
                <input type="text"
                name="department"
                placeholder="Department"
                required>
                <input type="text"
                       name="Event"
                       placeholder="Event details"
                       required>
                <input type="number"
                       name="count"
                       placeholder="Number of Participants"
                       min="1"
                       required>
                <button type="submit">Save Student</button>
            </form>

          <a href="/home" class="back"> Back to Home</a>

        </div>

        <div class="table-box">

            <h2>Registered Students</h2>

       <table>
    <tr>
        <th>ID</th>
        <th>Student ID</th>
        <th>Name</th>
        <th>Email</th>
        <th>Mobile</th>
        <th>Gender</th>
        <th>Department</th>
        <th>Actions</th>
    </tr>

    {% for student in student_list %}
    <tr>
        <td>{{ student['id'] }}</td>
        <td>{{ student['student_id'] }}</td>
        <td>{{ student['name'] }}</td>
        <td>{{ student['email'] }}</td>
        <td>{{ student['mobile'] }}</td>
        <td>{{ student['gender'] }}</td>
        <td>{{ student['department'] }}</td>

        <td>
            <a href="{{ url_for('edit_student', student_db_id=student['id']) }}">
                Edit
            </a>

            <form method="POST"
                  action="{{ url_for('delete_student', student_db_id=student['id']) }}"
                  onsubmit="return confirm('Are you sure?')">

                <button type="submit">Delete</button>
            </form>
        </td>
    </tr>

    {% else %}
    <tr>
        <td colspan="8">No students registered yet.</td>   
    </tr>
    {% endfor %}
</table>

        </div>

    </body>
    </html>
    """, student_list=student_list, message=message)



# EDIT STUDENT - COLOURFUL PAGE
@app.route('/edit/<int:student_db_id>', methods=['GET', 'POST'])
def edit_student(student_db_id):

    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (student_db_id,)
    ).fetchone()

    if student is None:
        conn.close()
        return "Student not found", 404

    # FIX: Define message before using it
    message = ""

    if request.method == 'POST':

        values = (
            request.form['student_id'].strip(),
            request.form['name'].strip(),
            request.form['email'].strip(),
            request.form['mobile'].strip(),
            request.form['gender'],
            request.form['department'].strip()
        )

        try:
            conn.execute("""
                UPDATE students
                SET student_id=?, name=?, email=?,
                    mobile=?, gender=?, department=?
                WHERE id=?
            """, values + (student_db_id,))

            conn.commit()
            conn.close()

            return redirect(url_for('students', saved=1))

        except sqlite3.IntegrityError:
            conn.rollback()
            message = "Student ID already exists! Please enter another ID."

    # Get latest student details
    student = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (student_db_id,)
    ).fetchone()

    conn.close()

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Edit Student</title>

        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea, #764ba2);
                min-height: 100vh;
                padding: 30px 15px;
            }

            .edit-box {
                background: white;
                max-width: 550px;
                margin: 30px auto;
                padding: 35px;
                border-radius: 18px;
                box-shadow: 0 8px 25px #0003;
            }

            h1 {
                text-align: center;
                color: #5a4fcf;
                margin-bottom: 12px;
            }

            .subtitle {
                text-align: center;
                color: #777;
                margin-bottom: 25px;
            }

            label {
                display: block;
                color: #444;
                font-weight: bold;
                margin-top: 13px;
            }

            input, select {
                width: 100%;
                padding: 13px;
                margin-top: 7px;
                border: 1px solid #ccc;
                border-radius: 8px;
                font-size: 15px;
            }

            input:focus, select:focus {
                outline: none;
                border-color: #5a4fcf;
            }

            .update-btn {
                width: 100%;
                padding: 14px;
                margin-top: 25px;
                background: #5a4fcf;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
            }

            .update-btn:hover {
                background: #06a88b;
            }

            .back-btn {
                display: block;
                text-align: center;
                margin-top: 20px;
                color: #5a4fcf;
                text-decoration: none;
                font-weight: bold;
            }

            .message {
                text-align: center;
                color: red;
                font-weight: bold;
                margin-bottom: 15px;
            }
        </style>
    </head>

    <body>

        <div class="edit-box">

            <h1>✏️ Edit Student</h1>

            <p class="subtitle">
                Update Student Information
            </p>

            {% if message %}
                <p class="message">{{ message }}</p>
            {% endif %}

            <form method="POST">

                <label>Student ID</label>
                <input type="text" name="student_id"
                    value="{{ student['student_id'] }}" required>

                <label>Student Name</label>
                <input type="text" name="name"
                    value="{{ student['name'] }}" required>

                <label>Email Address</label>
                <input type="email" name="email"
                    value="{{ student['email'] }}" required>

                <label>Mobile Number</label>
                <input type="tel" name="mobile"
                    value="{{ student['mobile'] }}" required>

                <label>Gender</label>
                <select name="gender" required>
                    <option value="Male"
                    {% if student['gender']=='Male' %}selected{% endif %}>
                    Male</option>

                    <option value="Female"
                    {% if student['gender']=='Female' %}selected{% endif %}>
                    Female</option>

                    <option value="Other"
                    {% if student['gender']=='Other' %}selected{% endif %}>
                    Other</option>
                </select>

                <label>Department</label>
                <input type="text" name="department"
                    value="{{ student['department'] }}" required>

                <button type="submit" class="update-btn">
                    💾 Update Student
                </button>

            </form>

            <a href="{{ url_for('students') }}" class="back-btn">
                ⬅ Back to Students
            </a>

        </div>

    </body>
    </html>
    """, student=student, message=message)


# FACULTY REGISTRATION AND FACULTY LIST
@app.route('/faculty', methods=['GET', 'POST'])
def faculty():

    message = ""

    if request.method == 'POST':

        faculty_id = request.form['faculty_id'].strip()
        name = request.form['name'].strip()
        email = request.form['email'].strip()
        mobile = request.form['mobile'].strip()
        gender = request.form['gender']
        department = request.form['department'].strip()
        designation = request.form['designation'].strip()

        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO faculty
                (faculty_id, name, email, mobile,
                 gender, department, designation)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                faculty_id, name, email, mobile,
                gender, department, designation
            ))

            conn.commit()
            conn.close()

            return redirect(url_for('events'))

        except sqlite3.IntegrityError:
            conn.close()
            message = "Faculty ID already exists!"

    conn = get_db_connection()

    faculty_list = conn.execute(
        "SELECT * FROM faculty ORDER BY id DESC"
    ).fetchall()

    conn.close()

    if request.args.get('saved') == '1':
        message = "Faculty details saved successfully!"

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Faculty Management</title>

        <style>
            * {
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea, #764ba2);
                min-height: 100vh;
                padding: 25px;
            }

            .box {
                background: white;
                color: #333;
                max-width: 550px;
                margin: 20px auto;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 8px 20px #0003;
            }

            h1, h2 {
                color: #5a4fcf;
                text-align: center;
                margin-bottom: 20px;
            }

            input, select {
                width: 100%;
                padding: 13px;
                margin: 9px 0;
                border: 1px solid #ccc;
                border-radius: 7px;
            }

            button {
                width: 100%;
                background: #5a4fcf;
                color: white;
                padding: 14px;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                font-size: 16px;
                margin-top: 15px;
            }

            button:hover {
                background: #06a88b;
            }

            .message {
                text-align: center;
                color: green;
                font-weight: bold;
                margin-bottom: 15px;
            }

            .error {
                color: red;
            }

            .back {
                display: block;
                text-align: center;
                margin-top: 20px;
                color: #5a4fcf;
                text-decoration: none;
                font-weight: bold;
            }

            .table-box {
                background: white;
                max-width: 1200px;
                margin: 25px auto;
                padding: 20px;
                border-radius: 15px;
                overflow-x: auto;
            }

            table {
                width: 100%;
                border-collapse: collapse;
                color: #333;
            }

            th, td {
                padding: 12px;
                border: 1px solid #ddd;
                text-align: left;
            }

            th {
                background: #5a4fcf;
                color: white;
            }

            tr:nth-child(even) {
                background: #f2f2f2;
            }
        </style>
    </head>

    <body>

        <div class="box">

            <h1>👩‍🏫 Faculty Registration</h1>

            {% if message %}
                <p class="message {% if 'already exists' in message %}error{% endif %}">
                    {{ message }}
                </p>
            {% endif %}

            <form method="POST">

                <input type="text" name="faculty_id"
                    placeholder="Faculty ID" required>

                <input type="text" name="name"
                    placeholder="Faculty Name" required>

                <input type="email" name="email"
                    placeholder="Email Address" required>

                <input type="tel" name="mobile"
                    placeholder="Mobile Number" required>

                <select name="gender" required>
                    <option value="">Select Gender</option>
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                    <option value="Other">Other</option>
                </select>

               

                <input type="text" name="designation"
                    placeholder="Designation" required>

                <input type="text"
                name="Event"
                placeholder="Event details"
                required>
                                     
                                            <input type="number"
                                             name="count"
                                            placeholder="Number of Participants"
                                            min="1"
                                            required>
                    

                <button type="submit">
                    Save Faculty
                </button>

            </form>

            <a href="/home" class="back">⬅ Back to Home</a>


        </div>

        <div class="table-box">

            <h2>📋 Registered Faculty</h2>

            <table>
                <tr>
                    <th>ID</th>
                    <th>Faculty ID</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Mobile</th>
                    <th>Gender</th>
                    <th>Department</th>
                    <th>Designation</th>
                    <th>Actions</th>
                </tr>

                {% for f in faculty_list %}
                <tr>
                    <td>{{ f['id'] }}</td>
                    <td>{{ f['faculty_id'] }}</td>
                    <td>{{ f['name'] }}</td>
                    <td>{{ f['email'] }}</td>
                    <td>{{ f['mobile'] }}</td>
                    <td>{{ f['gender'] }}</td>
                    <td>{{ f['department'] }}</td>
                    <td>{{ f['designation'] }}</td>
                   
                 <td>
    <a href="{{ url_for('edit_faculty', faculty_db_id=f['id']) }}">
        ✏️ Edit
    </a>

    <form method="POST"
          action="{{ url_for('delete_faculty', faculty_db_id=f['id']) }}"
          onsubmit="return confirm('Are you sure you want to delete this faculty?')">

        <button type="submit">🗑 Delete</button>
    </form>
</td>
                </tr>
                {% else %}
                <tr>
                    <td colspan="9">No faculty registered yet.</td>
                </tr>
                {% endfor %}
            </table>

        </div>

    </body>
    </html>
    """, faculty_list=faculty_list, message=message)

# EDIT FACULTY
@app.route('/edit_faculty/<int:faculty_db_id>', methods=['GET', 'POST'])
def edit_faculty(faculty_db_id):

    conn = get_db_connection()

    faculty = conn.execute(
        "SELECT * FROM faculty WHERE id=?",
        (faculty_db_id,)
    ).fetchone()

    if faculty is None:
        conn.close()
        return "Faculty not found", 404

    message = ""

    if request.method == 'POST':

        values = (
            request.form['faculty_id'].strip(),
            request.form['name'].strip(),
            request.form['email'].strip(),
            request.form['mobile'].strip(),
            request.form['gender'],
            request.form['department'].strip(),
            request.form['designation'].strip()
        )

        try:
            conn.execute("""
                UPDATE faculty
                SET faculty_id=?, name=?, email=?,
                    mobile=?, gender=?, department=?, designation=?,
                WHERE id=?
            """, values + (faculty_db_id,))

            conn.commit()
            conn.close()

            return redirect(url_for('events'))

        except sqlite3.IntegrityError:
            conn.rollback()
            message = "Faculty ID already exists!"

    conn.close()

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Edit Faculty</title>
        <style>
            body {
                font-family: Arial;
                background: linear-gradient(135deg, #667eea, #764ba2);
                min-height: 100vh;
                padding: 30px;
            }

            .box {
                background: white;
                max-width: 500px;
                margin: 30px auto;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 8px 20px #0003;
            }

            h1 {
                text-align: center;
                color: #5a4fcf;
            }

            input, select {
                width: 100%;
                padding: 12px;
                margin: 9px 0;
                box-sizing: border-box;
                border: 1px solid #ccc;
                border-radius: 7px;
            }

            button {
                width: 100%;
                padding: 14px;
                background: #5a4fcf;
                color: white;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                margin-top: 15px;
            }

            .message {
                color: red;
                text-align: center;
            }

            .back {
                display: block;
                text-align: center;
                margin-top: 20px;
                color: #5a4fcf;
                text-decoration: none;
            }
        </style>
    </head>

    <body>
        <div class="box">

            <h1>✏️ Edit Faculty</h1>

            {% if message %}
                <p class="message">{{ message }}</p>
            {% endif %}

            <form method="POST">

                <input name="faculty_id"
                    value="{{ faculty['faculty_id'] }}" required>

                <input name="name"
                    value="{{ faculty['name'] }}" required>

                <input type="email" name="email"
                    value="{{ faculty['email'] }}" required>

                <input name="mobile"
                    value="{{ faculty['mobile'] }}" required>

                <select name="gender" required>
                    <option value="Male"
                    {% if faculty['gender']=='Male' %}selected{% endif %}>Male</option>

                    <option value="Female"
                    {% if faculty['gender']=='Female' %}selected{% endif %}>Female</option>

                    <option value="Other"
                    {% if faculty['gender']=='Other' %}selected{% endif %}>Other</option>
                </select>

                <input name="department"
                    value="{{ faculty['department'] }}" required>

                <input name="designation"
                    value="{{ faculty['designation'] }}" required>

                <button type="submit">💾 Update Faculty</button>

            </form>

            <a href="{{ url_for('faculty') }}" class="back">
                ⬅ Back to Faculty
            </a>

        </div>
    </body>
    </html>
    """, faculty=faculty, message=message)


# DELETE FACULTY
@app.route('/delete_faculty/<int:faculty_db_id>', methods=['POST'])
def delete_faculty(faculty_db_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM faculty WHERE id=?",
        (faculty_db_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('faculty'))


# REPORTS DASHBOARD
@app.route('/reports')
def reports():

    conn = get_db_connection()

    # TOTAL COUNTS
    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    total_faculty = conn.execute(
        "SELECT COUNT(*) FROM faculty"
    ).fetchone()[0]

    total_courses = conn.execute(
        "SELECT COUNT(*) FROM courses"
    ).fetchone()[0]


    # DEPARTMENT-WISE STUDENT COUNT
    student_departments = conn.execute("""
        SELECT department, COUNT(*) AS total
        FROM students
        GROUP BY department
        ORDER BY total DESC
    """).fetchall()

    # DEPARTMENT-WISE FACULTY COUNT
    faculty_departments = conn.execute("""
        SELECT department, COUNT(*) AS total
        FROM faculty
        GROUP BY department
        ORDER BY total DESC
    """).fetchall()
    

    # COURSE DETAILS
    course_details = conn.execute("""
        SELECT course_id, course_name, department,
               duration, fees
        FROM courses
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Reports Dashboard</title>

        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea, #764ba2);
                min-height: 100vh;
                padding: 25px;
            }

            h1 {
                text-align: center;
                color: white;
                margin: 25px 0;
            }

            .dashboard {
                max-width: 1100px;
                margin: auto;
            }

            .cards {
                display: flex;
                justify-content: center;
                flex-wrap: wrap;
                gap: 20px;
                margin: 35px 0;
            }

            .card {
                background: white;
                color: #333;
                width: 250px;
                padding: 30px;
                border-radius: 15px;
                text-align: center;
                box-shadow: 0 8px 20px #0003;
                transition: 0.3s;
            }

            .card:hover {
                transform: translateY(-8px);
            }

            .card h2 {
                color: #5a4fcf;
                font-size: 35px;
                margin: 15px 0;
            }

            .card p {
                font-weight: bold;
                color: #666;
            }

            .report-box {
                background: white;
                color: #333;
                padding: 25px;
                margin: 25px auto;
                border-radius: 15px;
                box-shadow: 0 8px 20px #0003;
                overflow-x: auto;
            }

            .report-box h2 {
                text-align: center;
                color: #5a4fcf;
                margin-bottom: 20px;
            }

            table {
                width: 100%;
                border-collapse: collapse;
            }

            th, td {
                padding: 13px;
                border: 1px solid #ddd;
                text-align: center;
            }

            th {
                background: #5a4fcf;
                color: white;
            }

            tr:nth-child(even) {
                background: #f2f2f2;
            }

            .back {
                display: block;
                width: fit-content;
                margin: 30px auto;
                background: #ffd166;
                color: #22223b;
                padding: 13px 30px;
                border-radius: 25px;
                text-decoration: none;
                font-weight: bold;
            }

            .back:hover {
                background: #06d6a0;
            }
        </style>
    </head>

    <body>

        <div class="dashboard">

            <h1>📊 College Reports Dashboard</h1>

            <!-- TOTAL COUNT CARDS -->
            <div class="cards">

                <div class="card">
                    <h1>👨‍🎓</h1>
                    <h2>{{ total_students }}</h2>
                    <p>Total Students</p>
                </div>

                <div class="card">
                    <h1>👩‍🏫</h1>
                    <h2>{{ total_faculty }}</h2>
                    <p>Total Faculty</p>
                </div>


            </div>

            <!-- STUDENT REPORT -->
            <div class="report-box">

                <h2>🎓 Department-wise Student Report</h2>

                <table>
                    <tr>
                        <th>Department</th>
                        <th>Total Students</th>
                    </tr>

                    {% for item in student_departments %}
                    <tr>
                        <td>{{ item['department'] }}</td>
                        <td>{{ item['total'] }}</td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="2">No student records found.</td>
                    </tr>
                    {% endfor %}
                </table>

            </div>

            <!-- FACULTY REPORT -->
            <div class="report-box">

                <h2>👩‍🏫 Department-wise Faculty Report</h2>

                <table>
                    <tr>
                        <th>Department</th>
                        <th>Total Faculty</th>
                    </tr>

                    {% for item in faculty_departments %}
                    <tr>
                        <td>{{ item['department'] }}</td>
                        <td>{{ item['total'] }}</td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="2">No faculty records found.</td>
                    </tr>
                    {% endfor %}
                </table>

            </div>

            <div style="text-align:center; margin:25px;">
    <a href="/event_report"
       style="background:#5a4fcf;
              color:white;
              padding:15px 25px;
              border-radius:10px;
              text-decoration:none;
              font-weight:bold;">
        View Event Registration Report
    </a>
</div>

            <!-- COURSE REPORT -->
            <div class="report-box">

                <h2>📚 Course Details Report</h2>

                <table>
                    <tr>
                        <th>Course ID</th>
                        <th>Course Name</th>
                        <th>Department</th>
                        <th>Duration</th>
                        <th>Fees</th>
                    </tr>

                    {% for c in course_details %}
                    <tr>
                        <td>{{ c['course_id'] }}</td>
                        <td>{{ c['course_name'] }}</td>
                        <td>{{ c['department'] }}</td>
                        <td>{{ c['duration'] }}</td>
                        <td>₹{{ c['fees'] }}</td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="5">No course records found.</td>
                    </tr>
                    {% endfor %}
                </table>

            </div>

            <a href="/home" class="back">⬅ Back to Home</a>

        </div>

    </body>
    </html>
    """,
    total_students=total_students,
    total_faculty=total_faculty,
    total_courses=total_courses,
    student_departments=student_departments,
    faculty_departments=faculty_departments,
    course_details=course_details)





# DELETE STUDENT
@app.route('/delete/<int:student_db_id>', methods=['POST'])
def delete_student(student_db_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM students WHERE id=?",
        (student_db_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('events'))



# EVENT REGISTRATION - SAVE DETAILS
@app.route('/register_event', methods=['GET', 'POST'])
def register_event():

    event_name = request.args.get('event', 'College Event')

    if request.method == 'POST':

        event_name = request.form.get('event_name', event_name)
        student_name = request.form.get('student_name', '').strip()
        student_id = request.form.get('student_id', '').strip()
        email = request.form.get('email', '').strip()
        mobile = request.form.get('mobile', '').strip()
        gender = request.form.get('gender', '')
        department = request.form.get('department', '').strip()
        event_details = request.form.get('Event', '').strip()
        event_date = request.form.get('event_date', '')

        try:
            count = int(request.form.get('count', '1'))

            if count < 1:
                raise ValueError

            conn = get_db_connection()

            conn.execute("""
    INSERT INTO event_registrations
    (event_name, student_name, student_id, email,
     mobile, gender, department, event_details,
     participant_count, event_date)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    event_name, student_name, student_id, email,
    mobile, gender, department, event_details, count,
    event_date
       ))

            conn.commit()
            conn.close()

            return redirect(url_for('event_report'))

        except ValueError:
            return "Please enter a valid participant count.", 400

    
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <title>Event Registration</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #667eea, #764ba2);
            min-height: 100vh;
            padding: 30px 15px;
        }

        .registration-box {
            background: white;
            max-width: 500px;
            margin: 30px auto;
            padding: 35px;
            border-radius: 18px;
            box-shadow: 0 10px 30px #0003;
        }

        h2 {
            text-align: center;
            color: #5a4fcf;
            margin-bottom: 25px;
        }

        label {
            display: block;
            margin-top: 12px;
            color: #444;
            font-weight: bold;
        }

        input, select {
            display: block;
            width: 100%;
            padding: 13px;
            margin-top: 7px;
            border: 1px solid #ccc;
            border-radius: 8px;
            font-size: 15px;
        }

        input:focus, select:focus {
            outline: none;
            border-color: #667eea;
        }

        button {
            width: 100%;
            padding: 14px;
            margin-top: 22px;
            background: linear-gradient(90deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
        }

        button:hover {
            background: #5a4fcf;
        }

        .back {
            display: block;
            text-align: center;
            margin-top: 20px;
            color: #5a4fcf;
            text-decoration: none;
            font-weight: bold;
        }
    </style>
</head>

<body>

    <div class="registration-box">

        <h2>🎓 {{ event_name }} Registration</h2>

        <form method="POST">

            <input type="hidden" name="event_name"
                   value="{{ event_name }}">

            <label>Student Name</label>
            <input type="text" name="student_name"
                   placeholder="Enter Student Name" required>

            <label>Student ID</label>
            <input type="text" name="student_id"
                   placeholder="Enter Student ID" required>

            <label>Email</label>
            <input type="email" name="email"
                   placeholder="Enter Email Address" required>

            <label>Mobile Number</label>
            <input type="tel" name="mobile"
                   placeholder="Enter Mobile Number" required>

            <label>Gender</label>
            <select name="gender" required>
                <option value="">Select Gender</option>
                <option value="Male">Male</option>
                <option value="Female">Female</option>
                <option value="Other">Other</option>
            </select>

            <label>Department</label>
            <input type="text" name="department"
                   placeholder="Enter Department" required>

            <label>Event Details</label>
            <input type="text" name="Event"
                   placeholder="Enter Event Details" required>

            <label>Number of Participants</label>
            <input type="number" name="count"
            
                   placeholder="Number of Participants"
                   min="1" required>
                   <label>Event Date</label>
<input type="date" name="event_date" required>

            <button type="submit">
                Submit Registration
            </button>

        </form>

        <a href="/home" class="back">⬅ Back to Events</a>

    </div>

</body>
</html>
""", event_name=event_name)



# DISPLAY ALL EVENT REGISTRATIONS
@app.route('/event_registrations')
def event_registrations():

    conn = get_db_connection()

    registrations = conn.execute("""
        SELECT * FROM event_registrations
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    message = ""

    if request.args.get('saved') == '1':
        message = "Event Registration Saved Successfully!"

    return render_template_string("""
        <h1>Registered Event Details</h1>

        <h3 style="color:green">{{ message }}</h3>

        <table border="1" cellpadding="10"
               cellspacing="0" width="100%">

            <tr>
                <th>ID</th>
                <th>Event Name</th>
                <th>Student Name</th>
                <th>Student ID</th>
                <th>Email</th>
                <th>Mobile</th>
                <th>Gender</th>
                <th>Department</th>
                <th>Event Details</th>
                <th>Participants</th>
            </tr>

            {% for r in registrations %}
            <tr>
                <td>{{ r['id'] }}</td>
                <td>{{ r['event_name'] }}</td>
                <td>{{ r['student_name'] }}</td>
                <td>{{ r['student_id'] }}</td>
                <td>{{ r['email'] }}</td>
                <td>{{ r['mobile'] }}</td>
                <td>{{ r['gender'] }}</td>
                <td>{{ r['department'] }}</td>
                <td>{{ r['event_details'] }}</td>
                <td>{{ r['participant_count'] }}</td>
            </tr>
            {% else %}
            <tr>
                <td colspan="10">No Registrations Found</td>
            </tr>
            {% endfor %}

        </table>

        <br>
        <a href="/home">Back to Home</a>

    """, registrations=registrations, message=message)

# EVENT REGISTRATION REPORT
@app.route('/event_report')
def event_report():

    conn = get_db_connection()

    # Total event registrations
    total_registrations = conn.execute("""
        SELECT COUNT(*) FROM event_registrations
    """).fetchone()[0]

    # Total participants
    total_participants = conn.execute("""
        SELECT COALESCE(SUM(participant_count), 0)
        FROM event_registrations
    """).fetchone()[0]

    # Event-wise report
    event_summary = conn.execute("""
        SELECT event_name,
               COUNT(*) AS total_registrations,
               SUM(participant_count) AS total_participants
        FROM event_registrations
        GROUP BY event_name
        ORDER BY total_registrations DESC
    """).fetchall()

    # All registration details
    registrations = conn.execute("""
        SELECT * FROM event_registrations
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Event Registration Report</title>
        <style>
            body {
                font-family: Arial;
                background: linear-gradient(135deg,#667eea,#764ba2);
                padding: 25px;
            }

            h1, h2 {
                text-align: center;
                color: white;
            }

            .cards {
                display: flex;
                justify-content: center;
                gap: 20px;
                flex-wrap: wrap;
                margin: 25px;
            }

            .card {
                background: white;
                padding: 25px;
                border-radius: 12px;
                text-align: center;
                min-width: 220px;
            }

            .card h2 {
                color: #5a4fcf;
            }

            .report-box {
                background: white;
                padding: 20px;
                margin: 25px auto;
                border-radius: 12px;
                max-width: 1200px;
                overflow-x: auto;
            }

            table {
                width: 100%;
                border-collapse: collapse;
            }

            th, td {
                padding: 12px;
                border: 1px solid #ddd;
                text-align: center;
            }

            th {
                background: #5a4fcf;
                color: white;
            }

            tr:nth-child(even) {
                background: #f2f2f2;
            }

            .back {
                display: block;
                text-align: center;
                color: white;
                margin: 25px;
                font-weight: bold;
            }
        </style>
    </head>

    <body>

        <h1>Event Registration Report</h1>

        <div class="cards">
            <div class="card">
                <h2>{{ total_registrations }}</h2>
                <p>Total Registrations</p>
            </div>

            <div class="card">
                <h2>{{ total_participants }}</h2>
                <p>Total Participants</p>
            </div>
        </div>

        <div class="report-box">
            <h2 style="color:#5a4fcf;">Event-wise Summary</h2>

            <table>
                <tr>
                    <th>Event Name</th>
                    <th>Total Registrations</th>
                    <th>Total Participants</th>
                </tr>

                {% for item in event_summary %}
                <tr>
                    <td>{{ item['event_name'] }}</td>
                    <td>{{ item['total_registrations'] }}</td>
                    <td>{{ item['total_participants'] }}</td>
                </tr>
                {% else %}
                <tr>
                    <td colspan="3">No event records found.</td>
                </tr>
                {% endfor %}
            </table>
        </div>

        <div class="report-box">
            <h2 style="color:#5a4fcf;">All Registration Details</h2>

            <table>
                <tr>
                    <th>ID</th>
                    <th>Event Name</th>
                    <th>Student Name</th>
                    <th>Student ID</th>
                    <th>Email</th>
                    <th>Mobile</th>
                    <th>Gender</th>
                    <th>Department</th>
                    <th>Event Details</th>
                    <th>Participants</th>
                </tr>

                {% for r in registrations %}
                <tr>
                    <td>{{ r['id'] }}</td>
                    <td>{{ r['event_name'] }}</td>
                    <td>{{ r['student_name'] }}</td>
                    <td>{{ r['student_id'] }}</td>
                    <td>{{ r['email'] }}</td>
                    <td>{{ r['mobile'] }}</td>
                    <td>{{ r['gender'] }}</td>
                    <td>{{ r['department'] }}</td>
                    <td>{{ r['event_details'] }}</td>
                    <td>{{ r['participant_count'] }}</td>
                </tr>
                {% else %}
                <tr>
                    <td colspan="10">No registrations found.</td>
                </tr>
                {% endfor %}
            </table>
        </div>

        <a href="/reports" class="back">Back to Reports</a>
        <a href="/home" class="back">Back to Home</a>

    </body>
    </html>
    """,
    total_registrations=total_registrations,
    total_participants=total_participants,
    event_summary=event_summary,
    registrations=registrations)


# CONTACT PAGE
@app.route('/contact', methods=['GET', 'POST'])
def contact():

    message = ""
    error = False

    if request.method == 'POST':

        name = request.form['name'].strip()
        email = request.form['email'].strip()
        msg = request.form['message'].strip()

        try:
            mail = EmailMessage()

            mail['Subject'] = "New College Website Message"
            mail['From'] = os.environ.get('GMAIL_USER')
            mail['To'] = "prasanna.itsyntax@gmail.com"
            mail['Reply-To'] = email

            mail.set_content(f"""
New Message Received!

Student Name: {name}
Student Email: {email}

Message:
{msg}
""")

            with smtplib.SMTP('smtp.gmail.com', 587, timeout=30) as smtp:
              
                 smtp.ehlo()
                 smtp.starttls()
                 smtp.ehlo() 
                 smtp.login(
                    os.environ.get('GMAIL_USER'),
                    os.environ.get('GMAIL_APP_PASSWORD')
                )

                 smtp.send_message(mail)

            message = "Thank you! Your message has been sent successfully!"

        except Exception as e:
            print("Email Error:", e)
            message = "Email could not be sent. Please try again."
            error = True

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Contact Us - College Management</title>

        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea, #764ba2);
                min-height: 100vh;
                padding: 30px 15px;
            }

            .container {
                max-width: 1050px;
                margin: 30px auto;
                background: white;
                padding: 35px;
                border-radius: 20px;
                box-shadow: 0 10px 35px rgba(0,0,0,0.2);
            }

            h1 {
                text-align: center;
                color: #5a4fcf;
                font-size: 35px;
                margin-bottom: 30px;
            }

            .content {
                display: flex;
                gap: 30px;
                flex-wrap: wrap;
            }

            .details, .form-box {
                flex: 1;
                min-width: 280px;
                padding: 25px;
                border-radius: 15px;
            }

            .details {
                background: #f1f0ff;
                line-height: 2.5;
            }

            .details h2, .form-box h2 {
                color: #5a4fcf;
                margin-bottom: 20px;
                font-size: 23px;
            }

            .details p {
                color: #444;
                font-size: 15px;
            }

            .form-box {
                background: #fafaff;
            }

            input, textarea {
                width: 100%;
                padding: 14px;
                margin: 10px 0;
                border: 1px solid #d5d2f5;
                border-radius: 8px;
                font-size: 15px;
                font-family: Arial, sans-serif;
            }

            input:focus, textarea:focus {
                outline: none;
                border-color: #667eea;
                box-shadow: 0 0 5px #667eea;
            }

            textarea {
                resize: vertical;
            }

            button {
                width: 100%;
                padding: 14px;
                background: linear-gradient(135deg, #667eea, #764ba2);
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
                margin-top: 10px;
            }

            button:hover {
                background: #06a88b;
            }

            .success {
                color: green;
                text-align: center;
                margin-top: 15px;
                font-weight: bold;
            }

            .error {
                color: red;
            }

            .back {
                display: block;
                text-align: center;
                margin-top: 25px;
                color: #5a4fcf;
                text-decoration: none;
                font-weight: bold;
            }

            .back:hover {
                color: #06a88b;
            }

            .map-link {
                color: #5a4fcf;
                font-weight: bold;
                text-decoration: none;
            }

            .map-link:hover {
                text-decoration: underline;
            }

            @media(max-width: 600px) {
                body {
                    padding: 12px;
                }

                .container {
                    padding: 20px;
                }

                .content {
                    flex-direction: column;
                }

                h1 {
                    font-size: 27px;
                }
            }
        </style>
    </head>

    <body>

        <div class="container">

            <h1>📞 Contact Us</h1>

            <div class="content">

                <div class="details">

                    <h2>🎓 College Details</h2>

                    <p>🏛️ <b>College:</b>
                    University Post Graduate College</p>

                    <p>🎓 <b>University:</b>
                    Satavahana University</p>

                    <p>📚 <b>Courses:</b> MCA & MBA & MCOM</p>

                    <p>📍 <b>Location:</b>
                    Godavarikhani, Telangana</p>

                    <p>📮 <b>PIN Code:</b> 505209</p>

                    <p>📧 <b>Email:</b>
                    <a href="mailto:prasanna.itsyntax@gmail.com">
                    prasanna.itsyntax@gmail.com</a></p>

                    <p>
                    📍 <a class="map-link"
                    href="https://www.google.com/maps/search/?api=1&query=University+Post+Graduate+College+Godavarikhani"
                    target="_blank">
                    View College Location
                    </a>
                    </p>

                </div>

                <div class="form-box">

                    <h2>✉️ Send Us a Message</h2>

                    <form method="POST">

                        <input type="text"
                        name="name"
                        placeholder="Your Name"
                        required>

                        <input type="email"
                        name="email"
                        placeholder="Your Email"
                        required>

                        <textarea name="message"
                        placeholder="Your Message"
                        rows="6" required></textarea>

                        <button type="submit">
                        📩 Submit Message
                        </button>

                    </form>

                    {% if message %}
                        <p class="success {% if error %}error{% endif %}">
                            {{ message }}
                        </p>
                    {% endif %}

                </div>

            </div>

            <a href="/" class="back">
                ⬅ Back to Home
            </a>

        </div>

    </body>
    </html>
    """, message=message, error=error)

# RUN SERVER
if __name__ == '__main__':
    create_table()
    app.run(debug=True)
