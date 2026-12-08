import os
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from forms import RegisterForm, LoginForm
from models import db, User, Student

app = Flask(__name__, instance_relative_config=True)
app.config["SECRET_KEY"] = "ychon-lab10-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(app.instance_path, "app.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(app.static_folder, "uploads")

os.makedirs(app.instance_path, exist_ok=True)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route("/")
def home():
    return render_template("home.html", name="Ychon", section="BSECE-1B")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.lower()
        if User.query.filter_by(email=email).first():
            flash("Email already registered.")
        else:
            role = "admin" if User.query.count() == 0 else "viewer"
            user = User(
                email=email,
                password=generate_password_hash(form.password.data),
                role=role,
                display_name=email.split("@")[0]
            )
            db.session.add(user)
            db.session.commit()
            flash(f"Registration successful! Your role is {role}.")
            return redirect(url_for("login"))
    return render_template("register.html", form=form)

@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash("Login successful!")
            return redirect(url_for("students"))
        flash("Invalid email or password.")
    return render_template("login.html", form=form)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have logged out.")
    return redirect(url_for("home"))

@app.route("/students", methods=["GET", "POST"])
@login_required
def students():
    if request.method == "POST":
        if current_user.role != "admin":
            flash("Permission denied.")
            return redirect(url_for("students"))
        name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        if name and email and not Student.query.filter_by(email=email).first():
            db.session.add(Student(full_name=name, email=email))
            db.session.commit()
            flash("Student added successfully.")
        else:
            flash("Invalid details or email already exists.")
        return redirect(url_for("students"))
    return render_template("students.html", students=Student.query.all())

@app.route("/delete_student/<int:student_id>", methods=["POST"])
@login_required
def delete_student(student_id):
    if current_user.role != "admin":
        flash("Permission denied.")
    else:
        student = db.session.get(Student, student_id)
        if student:
            db.session.delete(student)
            db.session.commit()
            flash("Student deleted.")
    return redirect(url_for("students"))

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        name = request.form.get("display_name", "").strip()
        file = request.files.get("image")
        if name:
            current_user.display_name = name

        if file and file.filename:
            filename = secure_filename(file.filename)
            extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
            allowed = {"jpg", "jpeg", "png"}
            allowed_types = {"image/jpeg", "image/png"}
            if extension in allowed and file.mimetype in allowed_types:
                filename = f"user_{current_user.id}_{filename}"
                file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
                current_user.image_filename = filename
            else:
                flash("Only valid JPG, JPEG, and PNG images are allowed.")
                return redirect(url_for("profile"))

        db.session.commit()
        flash("Profile updated successfully.")
        return redirect(url_for("profile"))
    return render_template("profile.html")

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
