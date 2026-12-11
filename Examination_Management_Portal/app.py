
import os
from datetime import datetime, timezone, date, time

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash
)
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, UserMixin, login_user,
    login_required, logout_user, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash


# 1. Flask Configuration

app = Flask(__name__)
os.makedirs(app.instance_path, exist_ok=True)

app.config["SECRET_KEY"] = "emp-development-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///emp.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# 2. Flask Login Configuration

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


# 3. User Model

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )


# 4. Course Model

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    course_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )


# 5. Examination Model

class Examination(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(
        db.Integer, db.ForeignKey("course.id"), nullable=False
    )
    exam_title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    slot_creation_start = db.Column(db.DateTime, nullable=False)
    slot_creation_end = db.Column(db.DateTime, nullable=False)
    booking_start = db.Column(db.DateTime, nullable=False)
    booking_end = db.Column(db.DateTime, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )
    course = db.relationship("Course", backref="examinations")


# 6. Examiner Assignment Model

class ExaminerAssignment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    examination_id = db.Column(
        db.Integer, db.ForeignKey("examination.id"), nullable=False
    )
    examiner_id = db.Column(
        db.Integer, db.ForeignKey("user.id"), nullable=False
    )
    assigned_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        db.UniqueConstraint(
            "examination_id", "examiner_id",
            name="unique_examiner_assignment"
        ),
    )

    examination = db.relationship(
        "Examination", backref="examiner_assignments"
    )
    examiner = db.relationship(
        "User", backref="examiner_assignments"
    )


# 7. Exam Slot Model

class ExamSlot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    examination_id = db.Column(
        db.Integer, db.ForeignKey("examination.id"), nullable=False
    )
    examiner_id = db.Column(
        db.Integer, db.ForeignKey("user.id"), nullable=False
    )
    slot_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    capacity = db.Column(db.Integer, nullable=False, default=1)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )

    examination = db.relationship(
        "Examination", backref="exam_slots"
    )
    examiner = db.relationship(
        "User", backref="created_exam_slots"
    )


# 8. Booking Model (NEW)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(
        db.Integer, db.ForeignKey("user.id"), nullable=False
    )

    slot_id = db.Column(
        db.Integer, db.ForeignKey("exam_slot.id"), nullable=False
    )

    booking_time = db.Column(
        db.DateTime, default=datetime.now, nullable=False
    )

    status = db.Column(
        db.String(20), default="booked", nullable=False
    )

    __table_args__ = (
        db.UniqueConstraint(
            "student_id", "slot_id",
            name="unique_student_slot_booking"
        ),
    )

    student = db.relationship(
        "User", backref="student_bookings"
    )

    slot = db.relationship(
        "ExamSlot", backref="bookings"
    )



# 9. Evaluation Rubric Model

class EvaluationRubric(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    examination_id = db.Column(
        db.Integer,
        db.ForeignKey("examination.id"),
        nullable=False
    )

    criterion_name = db.Column(
        db.String(100),
        nullable=False
    )

    description = db.Column(db.Text)

    max_marks = db.Column(
        db.Float,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    examination = db.relationship(
        "Examination",
        backref="evaluation_rubrics"
    )


# 10. Student Evaluation Model

class Evaluation(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    booking_id = db.Column(
        db.Integer,
        db.ForeignKey("booking.id"),
        nullable=False,
        unique=True
    )

    examiner_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    total_marks = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    feedback = db.Column(db.Text)

    submitted_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    booking = db.relationship(
        "Booking",
        backref=db.backref("evaluation", uselist=False)
    )

    examiner = db.relationship(
        "User",
        backref="submitted_evaluations"
    )


# 11. Individual Marks for Each Rubric Criterion

class EvaluationDetail(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    evaluation_id = db.Column(
        db.Integer,
        db.ForeignKey("evaluation.id"),
        nullable=False
    )

    rubric_id = db.Column(
        db.Integer,
        db.ForeignKey("evaluation_rubric.id"),
        nullable=False
    )

    marks_obtained = db.Column(
        db.Float,
        nullable=False
    )

    evaluation = db.relationship(
        "Evaluation",
        backref="details"
    )

    rubric = db.relationship(
        "EvaluationRubric"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "evaluation_id",
            "rubric_id",
            name="unique_evaluation_rubric"
        ),
    )

# 9. Load Logged-in User

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# 10. Admin Permission Helper

def admin_required():
    if current_user.role != "admin":
        flash("Access denied. Admin permission required.")
        return False
    return True


# 11. Student Permission Helper

def student_required():
    if current_user.role != "student":
        flash("Only students can access this page.")
        return False
    return True


# 12. Create Default Admin

def create_admin():
    admin = User.query.filter_by(role="admin").first()

    if admin is None:
        admin = User(
            full_name="System Admin",
            email="admin@emp.com",
            password_hash=generate_password_hash("Admin@123"),
            role="admin",
            is_active=True
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin account created successfully!")
    else:
        print("Admin account already exists!")


# 13. Home Page

@app.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


# 14. Login

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):
            if not user.is_active:
                flash("Your examiner account is awaiting Admin approval.")
                return redirect(url_for("login"))

            login_user(user)
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


# 15. Registration

@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        role = request.form.get("role", "")

        if not full_name or not email or not password:
            flash("Please fill in all required fields.")
            return redirect(url_for("register"))

        if role not in ["student", "examiner"]:
            flash("Invalid registration role.")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("register"))

        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists.")
            return redirect(url_for("register"))

        new_user = User(
            full_name=full_name,
            email=email,
            password_hash=generate_password_hash(password),
            role=role,
            is_active=(role == "student")
        )

        db.session.add(new_user)
        db.session.commit()

        if role == "examiner":
            flash("Registration successful! Wait for Admin approval.")
        else:
            flash("Student registration successful! You can now log in.")

        return redirect(url_for("login"))

    return render_template("register.html")


# 16. Dashboard

@app.route("/dashboard")
@login_required
def dashboard():
    assigned_examinations = []
    student_bookings = []

    if current_user.role == "examiner":
        assigned_examinations = (
            Examination.query
            .join(ExaminerAssignment)
            .filter(
                ExaminerAssignment.examiner_id == current_user.id,
                Examination.is_active.is_(True)
            )
            .order_by(Examination.created_at.desc())
            .all()
        )

    elif current_user.role == "student":
        student_bookings = (
            Booking.query
            .filter_by(
                student_id=current_user.id,
                status="booked"
            )
            .order_by(Booking.booking_time.desc())
            .all()
        )

    return render_template(
        "dashboard.html",
        assigned_examinations=assigned_examinations,
        student_bookings=student_bookings
    )


# 17. Admin Examiner Management

@app.route("/admin/examiners")
@login_required
def admin_examiners():
    if not admin_required():
        return redirect(url_for("dashboard"))

    pending_examiners = User.query.filter_by(
        role="examiner", is_active=False
    ).order_by(User.created_at.desc()).all()

    approved_examiners = User.query.filter_by(
        role="examiner", is_active=True
    ).order_by(User.created_at.desc()).all()

    return render_template(
        "admin_examiners.html",
        pending_examiners=pending_examiners,
        approved_examiners=approved_examiners
    )


# 18. Approve Examiner

@app.route("/admin/approve/<int:user_id>", methods=["POST"])
@login_required
def approve_examiner(user_id):
    if not admin_required():
        return redirect(url_for("dashboard"))

    examiner = db.session.get(User, user_id)

    if examiner is None or examiner.role != "examiner":
        flash("Examiner not found.")
        return redirect(url_for("admin_examiners"))

    if examiner.is_active:
        flash("This examiner is already approved.")
    else:
        examiner.is_active = True
        db.session.commit()
        flash("Examiner approved successfully!")

    return redirect(url_for("admin_examiners"))


# 19. Reject Examiner

@app.route("/admin/reject/<int:user_id>", methods=["POST"])
@login_required
def reject_examiner(user_id):
    if not admin_required():
        return redirect(url_for("dashboard"))

    examiner = db.session.get(User, user_id)

    if examiner is None or examiner.role != "examiner":
        flash("Examiner not found.")
        return redirect(url_for("admin_examiners"))

    if examiner.is_active:
        flash("An approved examiner cannot be rejected here.")
    else:
        db.session.delete(examiner)
        db.session.commit()
        flash("Examiner registration rejected and removed.")

    return redirect(url_for("admin_examiners"))


# 20. Admin Course Management

@app.route("/admin/courses", methods=["GET", "POST"])
@login_required
def admin_courses():
    if not admin_required():
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        course_code = request.form.get(
            "course_code", ""
        ).strip().upper()
        course_name = request.form.get(
            "course_name", ""
        ).strip()
        description = request.form.get(
            "description", ""
        ).strip()

        if not course_code or not course_name:
            flash("Course code and course name are required.")
            return redirect(url_for("admin_courses"))

        if Course.query.filter_by(course_code=course_code).first():
            flash("This course code already exists.")
            return redirect(url_for("admin_courses"))

        new_course = Course(
            course_code=course_code,
            course_name=course_name,
            description=description,
            is_active=True
        )
        db.session.add(new_course)
        db.session.commit()

        flash("Course added successfully!")
        return redirect(url_for("admin_courses"))

    courses = Course.query.order_by(Course.course_code).all()
    return render_template("admin_courses.html", courses=courses)


# 21. Activate / Deactivate Course

@app.route("/admin/course/toggle/<int:course_id>", methods=["POST"])
@login_required
def toggle_course(course_id):
    if not admin_required():
        return redirect(url_for("dashboard"))

    course = db.session.get(Course, course_id)

    if course is None:
        flash("Course not found.")
    else:
        course.is_active = not course.is_active
        db.session.commit()
        flash(
            "Course activated successfully!"
            if course.is_active
            else "Course deactivated successfully!"
        )

    return redirect(url_for("admin_courses"))


# 22. Admin Examination Management

@app.route("/admin/examinations", methods=["GET", "POST"])
@login_required
def admin_examinations():
    if not admin_required():
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        course_id = request.form.get("course_id", type=int)
        exam_title = request.form.get("exam_title", "").strip()
        description = request.form.get("description", "").strip()

        slot_start_text = request.form.get("slot_creation_start", "")
        slot_end_text = request.form.get("slot_creation_end", "")
        booking_start_text = request.form.get("booking_start", "")
        booking_end_text = request.form.get("booking_end", "")

        if not course_id or not exam_title:
            flash("Please select a course and enter an examination title.")
            return redirect(url_for("admin_examinations"))

        course = db.session.get(Course, course_id)

        if course is None or not course.is_active:
            flash("Please select a valid active course.")
            return redirect(url_for("admin_examinations"))

        if not all([
            slot_start_text, slot_end_text,
            booking_start_text, booking_end_text
        ]):
            flash("All slot creation and booking dates are required.")
            return redirect(url_for("admin_examinations"))

        try:
            slot_start = datetime.fromisoformat(slot_start_text)
            slot_end = datetime.fromisoformat(slot_end_text)
            booking_start = datetime.fromisoformat(booking_start_text)
            booking_end = datetime.fromisoformat(booking_end_text)
        except ValueError:
            flash("Please enter all four dates and times correctly.")
            return redirect(url_for("admin_examinations"))

        if slot_start >= slot_end:
            flash("Slot creation end must be after its start.")
            return redirect(url_for("admin_examinations"))

        if booking_start >= booking_end:
            flash("Booking end must be after its start.")
            return redirect(url_for("admin_examinations"))

        new_exam = Examination(
            course_id=course.id,
            exam_title=exam_title,
            description=description,
            slot_creation_start=slot_start,
            slot_creation_end=slot_end,
            booking_start=booking_start,
            booking_end=booking_end,
            is_active=True
        )

        db.session.add(new_exam)
        db.session.commit()

        flash("Examination created successfully!")
        return redirect(url_for("admin_examinations"))

    active_courses = Course.query.filter_by(
        is_active=True
    ).order_by(Course.course_code).all()

    examinations = Examination.query.order_by(
        Examination.created_at.desc()
    ).all()

    return render_template(
        "admin_examinations.html",
        active_courses=active_courses,
        examinations=examinations
    )


# 23. Edit Examination

@app.route(
    "/admin/examination/<int:exam_id>/edit",
    methods=["GET", "POST"]
)
@login_required
def edit_examination(exam_id):
    if not admin_required():
        return redirect(url_for("dashboard"))

    examination = db.session.get(Examination, exam_id)

    if examination is None:
        flash("Examination not found.")
        return redirect(url_for("admin_examinations"))

    if request.method == "POST":
        exam_title = request.form.get("exam_title", "").strip()
        description = request.form.get("description", "").strip()

        slot_start_text = request.form.get("slot_creation_start", "")
        slot_end_text = request.form.get("slot_creation_end", "")
        booking_start_text = request.form.get("booking_start", "")
        booking_end_text = request.form.get("booking_end", "")

        if not exam_title:
            flash("Examination title is required.")
            return redirect(url_for(
                "edit_examination", exam_id=exam_id
            ))

        if not all([
            slot_start_text, slot_end_text,
            booking_start_text, booking_end_text
        ]):
            flash("All four date and time fields are required.")
            return redirect(url_for(
                "edit_examination", exam_id=exam_id
            ))

        try:
            slot_start = datetime.fromisoformat(slot_start_text)
            slot_end = datetime.fromisoformat(slot_end_text)
            booking_start = datetime.fromisoformat(booking_start_text)
            booking_end = datetime.fromisoformat(booking_end_text)
        except ValueError:
            flash("Please enter valid dates and times.")
            return redirect(url_for(
                "edit_examination", exam_id=exam_id
            ))

        if slot_start >= slot_end:
            flash("Slot creation end must be after its start.")
            return redirect(url_for(
                "edit_examination", exam_id=exam_id
            ))

        if booking_start >= booking_end:
            flash("Booking end must be after its start.")
            return redirect(url_for(
                "edit_examination", exam_id=exam_id
            ))

        examination.exam_title = exam_title
        examination.description = description
        examination.slot_creation_start = slot_start
        examination.slot_creation_end = slot_end
        examination.booking_start = booking_start
        examination.booking_end = booking_end

        db.session.commit()

        flash("Examination details updated successfully!")
        return redirect(url_for("admin_examinations"))

    return render_template(
        "admin_edit_examination.html",
        examination=examination
    )


# 24. Activate / Deactivate Examination

@app.route("/admin/examination/toggle/<int:exam_id>", methods=["POST"])
@login_required
def toggle_examination(exam_id):
    if not admin_required():
        return redirect(url_for("dashboard"))

    examination = db.session.get(Examination, exam_id)

    if examination is None:
        flash("Examination not found.")
    else:
        examination.is_active = not examination.is_active
        db.session.commit()
        flash(
            "Examination activated successfully!"
            if examination.is_active
            else "Examination deactivated successfully!"
        )

    return redirect(url_for("admin_examinations"))


# 25. Assign Examiners to Examination

@app.route(
    "/admin/examination/<int:exam_id>/assign",
    methods=["GET", "POST"]
)
@login_required
def assign_examiners(exam_id):
    if not admin_required():
        return redirect(url_for("dashboard"))

    examination = db.session.get(Examination, exam_id)

    if examination is None:
        flash("Examination not found.")
        return redirect(url_for("admin_examinations"))

    if request.method == "POST":
        selected_values = request.form.getlist("examiner_ids")

        try:
            selected_ids = {int(value) for value in selected_values}
        except ValueError:
            flash("Invalid examiner selection.")
            return redirect(url_for(
                "assign_examiners", exam_id=exam_id
            ))

        approved_examiners = User.query.filter(
            User.id.in_(selected_ids),
            User.role == "examiner",
            User.is_active.is_(True)
        ).all() if selected_ids else []

        if len(approved_examiners) != len(selected_ids):
            flash("One or more selected examiners are invalid or not approved.")
            return redirect(url_for(
                "assign_examiners", exam_id=exam_id
            ))

        existing_ids = {
            assignment.examiner_id
            for assignment in ExaminerAssignment.query.filter_by(
                examination_id=exam_id
            ).all()
        }

        added_count = 0

        for examiner in approved_examiners:
            if examiner.id not in existing_ids:
                db.session.add(ExaminerAssignment(
                    examination_id=exam_id,
                    examiner_id=examiner.id
                ))
                added_count += 1

        if added_count:
            db.session.commit()
            flash(f"{added_count} examiner(s) assigned successfully!")
        else:
            flash("No new examiners were selected for assignment.")

        return redirect(url_for(
            "assign_examiners", exam_id=exam_id
        ))

    approved_examiners = User.query.filter_by(
        role="examiner", is_active=True
    ).order_by(User.full_name).all()

    assignments = ExaminerAssignment.query.filter_by(
        examination_id=exam_id
    ).all()

    assigned_ids = {
        assignment.examiner_id for assignment in assignments
    }

    return render_template(
        "admin_assign_examiners.html",
        examination=examination,
        approved_examiners=approved_examiners,
        assignments=assignments,
        assigned_ids=assigned_ids
    )


# 26. Examiner Slot Management

@app.route(
    "/examiner/examination/<int:exam_id>/slots",
    methods=["GET", "POST"]
)
@login_required
def examiner_slots(exam_id):
    if current_user.role != "examiner":
        flash("Only examiners can manage examination slots.")
        return redirect(url_for("dashboard"))

    examination = db.session.get(Examination, exam_id)

    if examination is None or not examination.is_active:
        flash("Examination not found or inactive.")
        return redirect(url_for("dashboard"))

    assignment = ExaminerAssignment.query.filter_by(
        examination_id=exam_id,
        examiner_id=current_user.id
    ).first()

    if assignment is None:
        flash("You are not assigned to this examination.")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        now = datetime.now()

        if not (
            examination.slot_creation_start
            <= now
            <= examination.slot_creation_end
        ):
            flash("The slot creation period is currently closed.")
            return redirect(url_for(
                "examiner_slots", exam_id=exam_id
            ))

        slot_date_text = request.form.get("slot_date", "")
        start_time_text = request.form.get("start_time", "")
        end_time_text = request.form.get("end_time", "")
        capacity = request.form.get("capacity", type=int)

        try:
            slot_date = date.fromisoformat(slot_date_text)
            start_time = time.fromisoformat(start_time_text)
            end_time = time.fromisoformat(end_time_text)
        except ValueError:
            flash("Please enter a valid date and time.")
            return redirect(url_for(
                "examiner_slots", exam_id=exam_id
            ))

        if start_time >= end_time:
            flash("Slot end time must be later than start time.")
            return redirect(url_for(
                "examiner_slots", exam_id=exam_id
            ))

        if capacity is None or capacity <= 0:
            flash("Capacity must be at least 1.")
            return redirect(url_for(
                "examiner_slots", exam_id=exam_id
            ))

        slot_start = datetime.combine(slot_date, start_time)

        if slot_start <= now:
            flash("Please create a slot with a future date and time.")
            return redirect(url_for(
                "examiner_slots", exam_id=exam_id
            ))

        existing_slots = ExamSlot.query.filter_by(
            examiner_id=current_user.id,
            slot_date=slot_date,
            is_active=True
        ).all()

        for existing_slot in existing_slots:
            if (
                start_time < existing_slot.end_time
                and end_time > existing_slot.start_time
            ):
                flash("This slot overlaps with another slot you created.")
                return redirect(url_for(
                    "examiner_slots", exam_id=exam_id
                ))

        new_slot = ExamSlot(
            examination_id=exam_id,
            examiner_id=current_user.id,
            slot_date=slot_date,
            start_time=start_time,
            end_time=end_time,
            capacity=capacity,
            is_active=True
        )

        db.session.add(new_slot)
        db.session.commit()

        flash("Examination slot created successfully!")
        return redirect(url_for(
            "examiner_slots", exam_id=exam_id
        ))

    slots = ExamSlot.query.filter_by(
        examination_id=exam_id,
        examiner_id=current_user.id
    ).order_by(
        ExamSlot.slot_date, ExamSlot.start_time
    ).all()

    return render_template(
        "examiner_slots.html",
        examination=examination,
        slots=slots
    )


# 27. Student: Search Active Examinations (NEW)

@app.route("/student/examinations")
@login_required
def student_examinations():
    if not student_required():
        return redirect(url_for("dashboard"))

    examinations = (
        Examination.query
        .join(Course)
        .filter(
            Examination.is_active.is_(True),
            Course.is_active.is_(True)
        )
        .order_by(Examination.created_at.desc())
        .all()
    )

    now = datetime.now()

    return render_template(
        "student_examinations.html",
        examinations=examinations,
        now=now
    )


# 28. Student: View Available Slots (NEW)

@app.route("/student/examination/<int:exam_id>/slots")
@login_required
def student_slots(exam_id):
    if not student_required():
        return redirect(url_for("dashboard"))

    examination = db.session.get(Examination, exam_id)

    if (
        examination is None
        or not examination.is_active
        or not examination.course.is_active
    ):
        flash("Examination not found or unavailable.")
        return redirect(url_for("student_examinations"))

    slots = ExamSlot.query.filter_by(
        examination_id=exam_id,
        is_active=True
    ).order_by(
        ExamSlot.slot_date,
        ExamSlot.start_time
    ).all()

    slot_details = []

    for slot in slots:
        booked_count = Booking.query.filter_by(
            slot_id=slot.id,
            status="booked"
        ).count()

        slot_details.append({
            "slot": slot,
            "booked_count": booked_count,
            "remaining": slot.capacity - booked_count
        })

    now = datetime.now()

    return render_template(
        "student_slots.html",
        examination=examination,
        slot_details=slot_details,
        now=now
    )



# 29. Student: Book a Slot

@app.route("/student/book/<int:slot_id>", methods=["POST"])
@login_required
def book_slot(slot_id):

    if not student_required():
        return redirect(url_for("dashboard"))

    slot = db.session.get(ExamSlot, slot_id)

    if slot is None or not slot.is_active:
        flash("This slot is unavailable.")
        return redirect(url_for("student_examinations"))

    examination = slot.examination
    now = datetime.now()

    if not examination.is_active or not examination.course.is_active:
        flash("This examination is no longer available.")
        return redirect(url_for("student_examinations"))

    if not (
        examination.booking_start
        <= now
        <= examination.booking_end
    ):
        flash("The booking period for this examination is closed.")
        return redirect(url_for(
            "student_slots", exam_id=examination.id
        ))

    slot_start = datetime.combine(
        slot.slot_date, slot.start_time
    )

    if slot_start <= now:
        flash("You cannot book a slot that has already started.")
        return redirect(url_for(
            "student_slots", exam_id=examination.id
        ))

    # Check whether this student has a previous booking
    existing_booking = Booking.query.filter_by(
        student_id=current_user.id,
        slot_id=slot.id
    ).first()

    # Case 1: An active booking already exists
    if existing_booking and existing_booking.status == "booked":
        flash("You have already booked this slot.")
        return redirect(url_for(
            "student_slots", exam_id=examination.id
        ))

    # Count currently active bookings
    booked_count = Booking.query.filter_by(
        slot_id=slot.id,
        status="booked"
    ).count()

    if booked_count >= slot.capacity:
        flash("Sorry, this slot is already full.")
        return redirect(url_for(
            "student_slots", exam_id=examination.id
        ))

    # Case 2: A cancelled booking exists
    # Reactivate the old record instead of creating a duplicate
    if existing_booking and existing_booking.status == "cancelled":

        existing_booking.status = "booked"
        existing_booking.booking_time = now

        db.session.commit()

        flash("Your previous booking has been successfully reactivated!")

    # Case 3: No previous booking exists
    else:

        new_booking = Booking(
            student_id=current_user.id,
            slot_id=slot.id,
            booking_time=now,
            status="booked"
        )

        db.session.add(new_booking)
        db.session.commit()

        flash("Your examination slot has been booked successfully!")

    return redirect(url_for("student_bookings"))



# 30. Student: My Bookings (NEW)

@app.route("/student/bookings")
@login_required
def student_bookings():
    if not student_required():
        return redirect(url_for("dashboard"))

    bookings = (
        Booking.query
        .filter_by(
            student_id=current_user.id,
            status="booked"
        )
        .order_by(Booking.booking_time.desc())
        .all()
    )

    return render_template(
        "student_bookings.html",
        bookings=bookings
    )


# 31. Student: Cancel Booking (NEW)

@app.route("/student/booking/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    if not student_required():
        return redirect(url_for("dashboard"))

    booking = db.session.get(Booking, booking_id)

    if (
        booking is None
        or booking.student_id != current_user.id
        or booking.status != "booked"
    ):
        flash("Booking not found.")
        return redirect(url_for("student_bookings"))

    examination = booking.slot.examination
    now = datetime.now()

    if now > examination.booking_end:
        flash("The booking cancellation period has ended.")
        return redirect(url_for("student_bookings"))

    booking.status = "cancelled"
    db.session.commit()

    flash("Your booking has been cancelled successfully.")
    return redirect(url_for("student_bookings"))


# Admin: Manage Evaluation Rubric

@app.route(
    "/admin/examination/<int:exam_id>/rubric",
    methods=["GET", "POST"]
)
@login_required
def admin_rubric(exam_id):

    if not admin_required():
        return redirect(url_for("dashboard"))

    examination = db.session.get(Examination, exam_id)

    if examination is None:
        flash("Examination not found.")
        return redirect(url_for("admin_examinations"))

    if request.method == "POST":

        criterion_name = request.form.get(
            "criterion_name", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        max_marks = request.form.get(
            "max_marks", type=float
        )

        if not criterion_name:
            flash("Criterion name is required.")

        elif max_marks is None or max_marks <= 0:
            flash("Maximum marks must be greater than zero.")

        else:
            rubric = EvaluationRubric(
                examination_id=exam_id,
                criterion_name=criterion_name,
                description=description,
                max_marks=max_marks
            )

            db.session.add(rubric)
            db.session.commit()

            flash("Evaluation criterion added successfully!")

            return redirect(url_for(
                "admin_rubric", exam_id=exam_id
            ))

    rubrics = EvaluationRubric.query.filter_by(
        examination_id=exam_id
    ).order_by(EvaluationRubric.id).all()

    total_max_marks = sum(
        rubric.max_marks for rubric in rubrics
    )

    return render_template(
        "admin_rubric.html",
        examination=examination,
        rubrics=rubrics,
        total_max_marks=total_max_marks
    )


# 32. Admin: View All Student Bookings

@app.route("/admin/bookings")
@login_required
def admin_bookings():
    if not admin_required():
        return redirect(url_for("dashboard"))

    bookings = (
        Booking.query
        .order_by(Booking.booking_time.desc())
        .all()
    )

    return render_template(
        "admin_bookings.html",
        bookings=bookings
    )



# Examiner: View Students Booked in a Slot

@app.route("/examiner/slot/<int:slot_id>/students")
@login_required
def examiner_slot_students(slot_id):

    if current_user.role != "examiner":
        flash("Only examiners can view booked students.")
        return redirect(url_for("dashboard"))

    slot = db.session.get(ExamSlot, slot_id)

    if slot is None or slot.examiner_id != current_user.id:
        flash("Slot not found or access denied.")
        return redirect(url_for("dashboard"))

    bookings = (
        Booking.query
        .filter_by(
            slot_id=slot.id,
            status="booked"
        )
        .order_by(Booking.booking_time.asc())
        .all()
    )

    return render_template(
        "examiner_slot_students.html",
        slot=slot,
        bookings=bookings
    )


# Examiner: Evaluate a Booked Student

@app.route(
    "/examiner/booking/<int:booking_id>/evaluate",
    methods=["GET", "POST"]
)
@login_required
def examiner_evaluate_student(booking_id):

    # 1. Check examiner role
    if current_user.role != "examiner":
        flash("Only examiners can evaluate students.")
        return redirect(url_for("dashboard"))

    # 2. Find the booking
    booking = db.session.get(Booking, booking_id)

    if booking is None or booking.status != "booked":
        flash("Active student booking not found.")
        return redirect(url_for("dashboard"))

    slot = booking.slot
    examination = slot.examination

    # 3. Verify slot ownership
    if slot.examiner_id != current_user.id:
        flash("You are not authorized to evaluate this student.")
        return redirect(url_for("dashboard"))

    # 4. Verify examiner assignment
    assignment = ExaminerAssignment.query.filter_by(
        examination_id=examination.id,
        examiner_id=current_user.id
    ).first()

    if assignment is None:
        flash("You are not assigned to this examination.")
        return redirect(url_for("dashboard"))

    # 5. Check whether evaluation already exists
    existing_evaluation = Evaluation.query.filter_by(
        booking_id=booking.id
    ).first()

    if existing_evaluation:
        flash("This student has already been evaluated.")
        return redirect(url_for(
            "examiner_slot_students",
            slot_id=slot.id
        ))

    # 6. Get examination rubric
    rubrics = EvaluationRubric.query.filter_by(
        examination_id=examination.id
    ).order_by(EvaluationRubric.id).all()

    if not rubrics:
        flash("No evaluation rubric exists for this examination.")
        return redirect(url_for(
            "examiner_slot_students",
            slot_id=slot.id
        ))

    # 7. Process submitted evaluation
    if request.method == "POST":

        marks_list = []
        validation_error = None

        for rubric in rubrics:

            marks = request.form.get(
                f"marks_{rubric.id}",
                type=float
            )

            if marks is None:
                validation_error = (
                    f"Enter valid marks for {rubric.criterion_name}."
                )
                break

            if marks != marks or marks < 0 or marks > rubric.max_marks:
                validation_error = (
                    f"Marks for {rubric.criterion_name} "
                    f"must be between 0 and {rubric.max_marks}."
                )
                break

            marks_list.append((rubric, marks))

        feedback = request.form.get(
            "feedback", ""
        ).strip()

        if validation_error:
            flash(validation_error)

        else:

            # 8. Calculate total marks
            total_marks = sum(
                marks for rubric, marks in marks_list
            )

            # 9. Create evaluation record
            evaluation = Evaluation(
                booking_id=booking.id,
                examiner_id=current_user.id,
                total_marks=total_marks,
                feedback=feedback
            )

            db.session.add(evaluation)
            db.session.flush()

            # 10. Save marks for individual criteria
            for rubric, marks in marks_list:

                detail = EvaluationDetail(
                    evaluation_id=evaluation.id,
                    rubric_id=rubric.id,
                    marks_obtained=marks
                )

                db.session.add(detail)

            # 11. Commit evaluation to database
            db.session.commit()

            flash("Student evaluation submitted successfully!")

            return redirect(url_for(
                "examiner_slot_students",
                slot_id=slot.id
            ))

    # 12. Display evaluation page
    return render_template(
        "examiner_evaluate_student.html",
        booking=booking,
        rubrics=rubrics
    )

# Student: View Results and Feedback
@app.route("/student/results")
@login_required
def student_results():
    if not student_required():
        return redirect(url_for("dashboard"))

    evaluations = (
        Evaluation.query
        .join(Booking, Evaluation.booking_id == Booking.id)
        .filter(Booking.student_id == current_user.id)
        .order_by(Evaluation.submitted_at.desc())
        .all()
    )

    results = []

    for evaluation in evaluations:
        max_marks = sum(
            detail.rubric.max_marks
            for detail in evaluation.details
        )

        results.append({
            "evaluation": evaluation,
            "max_marks": max_marks
        })

    return render_template(
        "student_results.html",
        results=results
    )




# Student: View and Update Profile
@app.route("/student/profile", methods=["GET", "POST"])
@login_required
def student_profile():
    if not student_required():
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        action = request.form.get("action")

        if action == "update_profile":

            full_name = request.form.get("full_name", "").strip()
            email = request.form.get("email", "").strip().lower()

            if not full_name or not email:
                flash("Name and email are required.")

            elif User.query.filter(
                User.email == email,
                User.id != current_user.id
            ).first():
                flash("This email is already registered.")

            else:
                current_user.full_name = full_name
                current_user.email = email
                db.session.commit()

                flash("Profile updated successfully!")
                return redirect(url_for("student_profile"))

        elif action == "change_password":

            current_password = request.form.get("current_password", "")
            new_password = request.form.get("new_password", "")
            confirm_password = request.form.get("confirm_password", "")

            if not check_password_hash(
                current_user.password_hash, current_password
            ):
                flash("Your current password is incorrect.")

            elif len(new_password) < 8:
                flash("New password must contain at least 8 characters.")

            elif new_password != confirm_password:
                flash("New password and confirmation do not match.")

            else:
                current_user.password_hash = generate_password_hash(
                    new_password
                )
                db.session.commit()

                flash("Password changed successfully!")
                return redirect(url_for("student_profile"))

    return render_template("student_profile.html")


# Admin: Reschedule Student Booking
@app.route(
    "/admin/booking/<int:booking_id>/reschedule",
    methods=["GET", "POST"]
)
@login_required
def admin_reschedule_booking(booking_id):

    if not admin_required():
        return redirect(url_for("dashboard"))

    booking = db.session.get(Booking, booking_id)

    if booking is None or booking.status != "booked":
        flash("Active booking not found.")
        return redirect(url_for("admin_bookings"))

    if booking.evaluation:
        flash("An evaluated booking cannot be rescheduled.")
        return redirect(url_for("admin_bookings"))

    examination = booking.slot.examination

    available_slots = (
        ExamSlot.query
        .filter(
            ExamSlot.examination_id == examination.id,
            ExamSlot.is_active == True,
            ExamSlot.id != booking.slot_id
        )
        .order_by(ExamSlot.slot_date, ExamSlot.start_time)
        .all()
    )

    # Keep only future slots with available capacity.
    now = datetime.now()
    available_slots = [
        slot for slot in available_slots
        if datetime.combine(slot.slot_date, slot.start_time) > now
        and Booking.query.filter_by(
            slot_id=slot.id,
            status="booked"
        ).count() < slot.capacity
    ]

    if request.method == "POST":

        target_slot_id = request.form.get(
            "slot_id", type=int
        )

        target_slot = db.session.get(
            ExamSlot, target_slot_id
        ) if target_slot_id else None

        if target_slot not in available_slots:
            flash("Please select a valid available slot.")
            return redirect(url_for(
                "admin_reschedule_booking",
                booking_id=booking.id
            ))

        # Check whether this student already has a
        # booking record for the selected slot.
        existing_booking = Booking.query.filter_by(
            student_id=booking.student_id,
            slot_id=target_slot.id
        ).first()

        if existing_booking and existing_booking.status == "booked":
            flash("Student has already booked this slot.")

        elif existing_booking and existing_booking.status == "cancelled":

            # Preserve the old booking as cancelled and
            # reactivate the previous target booking.
            booking.status = "cancelled"
            existing_booking.status = "booked"
            existing_booking.booking_time = datetime.now()
            db.session.commit()

            flash("Booking successfully rescheduled!")

            return redirect(url_for("admin_bookings"))

        else:
            booking.slot_id = target_slot.id
            booking.booking_time = datetime.now()
            db.session.commit()

            flash("Booking successfully rescheduled!")
            return redirect(url_for("admin_bookings"))

    return render_template(
        "admin_reschedule_booking.html",
        booking=booking,
        available_slots=available_slots
    )


# Remove Examiner Assignment
@app.route(
    "/admin/examiner-assignment/<int:assignment_id>/remove",
    methods=["POST"]
)
@login_required
def remove_examiner_assignment(assignment_id):

    if not admin_required():
        return redirect(url_for("dashboard"))

    assignment = db.session.get(
        ExaminerAssignment,
        assignment_id
    )

    if assignment is None:
        flash("Examiner assignment not found.")
        return redirect(url_for("admin_examinations"))

    exam_id = assignment.examination_id
    examiner_id = assignment.examiner_id

    # Find all slots belonging to this examiner for this examination.
    examiner_slots = ExamSlot.query.filter_by(
        examination_id=exam_id,
        examiner_id=examiner_id
    ).all()

    # Check whether any booked student is still awaiting evaluation.
    pending_students = []

    for slot in examiner_slots:
        bookings = Booking.query.filter_by(
            slot_id=slot.id,
            status="booked"
        ).all()

        for booking in bookings:
            if booking.evaluation is None:
                pending_students.append(booking)

    if pending_students:
        flash(
            "Cannot remove this examiner. "
            "Some booked students are still awaiting evaluation. "
            "Complete their evaluations or reschedule their bookings first."
        )
        return redirect(url_for(
            "assign_examiners",
            exam_id=exam_id
        ))

    # Deactivate the examiner's remaining active slots.
    # Existing slot and booking records are preserved.
    for slot in examiner_slots:
        slot.is_active = False

    # Remove only the assignment record.
    db.session.delete(assignment)
    db.session.commit()

    flash("Examiner assignment removed successfully!")

    return redirect(url_for(
        "assign_examiners",
        exam_id=exam_id
    ))

# 32. Logout

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have logged out successfully.")
    return redirect(url_for("login"))


# 33. Run Application

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        create_admin()

    app.run(debug=True)
