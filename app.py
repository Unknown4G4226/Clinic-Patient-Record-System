import os
from datetime import datetime, timezone
import click
from flask import Flask, render_template, redirect, url_for, flash, request, abort
from extensions import db, login_manager, csrf
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import or_
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    login_manager.login_view = "login"
    login_manager.login_message_category = "warning"

    from models import User, Patient, Appointment, MedicalRecord, ClinicService

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    def roles_required(*roles):
        def decorator(fn):
            from functools import wraps
            @wraps(fn)
            @login_required
            def wrapped(*args, **kwargs):
                if current_user.role not in roles:
                    abort(403)
                return fn(*args, **kwargs)
            return wrapped
        return decorator

    @app.context_processor
    def inject_helpers():
        return {"roles_required": roles_required}

    @app.route("/")
    def home():
        return redirect(url_for("dashboard") if current_user.is_authenticated else url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            user = User.query.filter_by(username=username, is_active=True).first()
            if user and user.check_password(password):
                login_user(user)
                flash("Welcome back.", "success")
                return redirect(request.args.get("next") or url_for("dashboard"))
            flash("Invalid username or password.", "danger")
        return render_template("login.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            full_name = request.form.get("full_name", "").strip()
            username = request.form.get("username", "").strip().lower()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            confirm = request.form.get("confirm_password", "")
            if not full_name or not username or not password:
                flash("Name, username, and password are required.", "danger")
            elif len(password) < 10:
                flash("Use a password with at least 10 characters.", "danger")
            elif password != confirm:
                flash("Passwords do not match.", "danger")
            elif User.query.filter(or_(User.username == username, User.email == email)).first():
                flash("Username or email is already registered.", "danger")
            else:
                # Public sign-up is deliberately restricted to the least-privileged staff role.
                user = User(full_name=full_name, username=username, email=email or None, role="clerk")
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                flash("Account created. You can now sign in.", "success")
                return redirect(url_for("login"))
        return render_template("register.html")

    @app.post("/logout")
    @login_required
    def logout():
        logout_user()
        flash("You have been signed out.", "info")
        return redirect(url_for("login"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        return render_template("dashboard.html",
            patient_count=Patient.query.count(),
            appointment_count=Appointment.query.count(),
            record_count=MedicalRecord.query.count(),
            user_count=User.query.count(),
            upcoming=Appointment.query.order_by(Appointment.appointment_date.asc()).limit(6).all())

    @app.route("/patients")
    @roles_required("admin", "clerk", "doctor")
    def patients():
        q = request.args.get("q", "").strip()
        query = Patient.query
        if q:
            like = f"%{q}%"
            query = query.filter(or_(Patient.patient_number.like(like), Patient.first_name.like(like),
                Patient.middle_name.like(like), Patient.last_name.like(like), Patient.contact_number.like(like)))
        return render_template("patients/index.html", patients=query.order_by(Patient.created_at.desc()).all(), q=q)

    def patient_form(patient=None):
        data = request.form
        patient.patient_number = data.get("patient_number", "").strip()
        patient.first_name = data.get("first_name", "").strip()
        patient.middle_name = data.get("middle_name", "").strip() or None
        patient.last_name = data.get("last_name", "").strip()
        patient.sex = data.get("sex") or None
        patient.birth_date = datetime.strptime(data["birth_date"], "%Y-%m-%d").date() if data.get("birth_date") else None
        patient.address = data.get("address", "").strip() or None
        patient.contact_number = data.get("contact_number", "").strip() or None

    @app.route("/patients/new", methods=["GET", "POST"])
    @roles_required("admin", "clerk")
    def patient_new():
        if request.method == "POST":
            patient = Patient()
            try:
                patient_form(patient)
                if not patient.patient_number or not patient.first_name or not patient.last_name:
                    raise ValueError("Patient number, first name, and last name are required.")
                if Patient.query.filter_by(patient_number=patient.patient_number).first():
                    raise ValueError("That patient number already exists.")
                db.session.add(patient); db.session.commit()
                flash("Patient added.", "success")
                return redirect(url_for("patient_detail", patient_id=patient.id))
            except (ValueError, KeyError) as exc:
                db.session.rollback(); flash(str(exc), "danger")
        return render_template("patients/form.html", patient=None, heading="Add patient")

    @app.route("/patients/<int:patient_id>")
    @roles_required("admin", "clerk", "doctor")
    def patient_detail(patient_id):
        patient = db.get_or_404(Patient, patient_id)
        return render_template("patients/detail.html", patient=patient)

    @app.route("/patients/<int:patient_id>/edit", methods=["GET", "POST"])
    @roles_required("admin", "clerk")
    def patient_edit(patient_id):
        patient = db.get_or_404(Patient, patient_id)
        if request.method == "POST":
            try:
                patient_form(patient)
                duplicate = Patient.query.filter(Patient.patient_number == patient.patient_number, Patient.id != patient.id).first()
                if duplicate: raise ValueError("That patient number is already in use.")
                if not patient.first_name or not patient.last_name: raise ValueError("First and last name are required.")
                db.session.commit(); flash("Patient updated.", "success")
                return redirect(url_for("patient_detail", patient_id=patient.id))
            except (ValueError, KeyError) as exc:
                db.session.rollback(); flash(str(exc), "danger")
        return render_template("patients/form.html", patient=patient, heading="Edit patient")

    @app.post("/patients/<int:patient_id>/delete")
    @roles_required("admin", "clerk")
    def patient_delete(patient_id):
        patient = db.get_or_404(Patient, patient_id)
        db.session.delete(patient); db.session.commit()
        flash("Patient and associated records/appointments deleted.", "info")
        return redirect(url_for("patients"))

    @app.route("/appointments")
    @roles_required("admin", "clerk", "doctor")
    def appointments():
        return render_template("appointments/index.html", appointments=Appointment.query.order_by(Appointment.appointment_date.desc()).all())

    @app.route("/appointments/new", methods=["GET", "POST"])
    @roles_required("admin", "clerk")
    def appointment_new():
        if request.method == "POST":
            try:
                item = Appointment(patient_id=int(request.form["patient_id"]),
                    appointment_date=datetime.strptime(request.form["appointment_date"], "%Y-%m-%d").date(),
                    appointment_time=request.form.get("appointment_time") or None,
                    reason=request.form.get("reason") or None, status=request.form.get("status") or "Scheduled")
                db.session.add(item); db.session.commit(); flash("Appointment created.", "success")
                return redirect(url_for("appointments"))
            except (ValueError, KeyError):
                db.session.rollback(); flash("Please provide a valid patient and appointment date.", "danger")
        return render_template("appointments/form.html", item=None, patients=Patient.query.order_by(Patient.last_name).all())

    @app.route("/appointments/<int:item_id>/edit", methods=["GET", "POST"])
    @roles_required("admin", "clerk")
    def appointment_edit(item_id):
        item = db.get_or_404(Appointment, item_id)
        if request.method == "POST":
            try:
                item.patient_id = int(request.form["patient_id"])
                item.appointment_date = datetime.strptime(request.form["appointment_date"], "%Y-%m-%d").date()
                item.appointment_time = request.form.get("appointment_time") or None
                item.reason = request.form.get("reason") or None
                item.status = request.form.get("status") or "Scheduled"
                db.session.commit(); flash("Appointment updated.", "success"); return redirect(url_for("appointments"))
            except (ValueError, KeyError):
                db.session.rollback(); flash("Please check the appointment details.", "danger")
        return render_template("appointments/form.html", item=item, patients=Patient.query.order_by(Patient.last_name).all())

    @app.post("/appointments/<int:item_id>/delete")
    @roles_required("admin", "clerk")
    def appointment_delete(item_id):
        db.session.delete(db.get_or_404(Appointment, item_id)); db.session.commit()
        flash("Appointment deleted.", "info"); return redirect(url_for("appointments"))

    @app.route("/records")
    @roles_required("admin", "doctor")
    def records():
        return render_template("records/index.html", records=MedicalRecord.query.order_by(MedicalRecord.record_date.desc()).all())

    @app.route("/records/new", methods=["GET", "POST"])
    @roles_required("admin", "doctor")
    def record_new():
        if request.method == "POST":
            try:
                item = MedicalRecord(patient_id=int(request.form["patient_id"]),
                    diagnosis=request.form["diagnosis"].strip(), treatment=request.form.get("treatment") or None,
                    prescription=request.form.get("prescription") or None, notes=request.form.get("notes") or None,
                    author_id=current_user.id)
                if not item.diagnosis: raise ValueError()
                db.session.add(item); db.session.commit(); flash("Medical record created.", "success")
                return redirect(url_for("records"))
            except (ValueError, KeyError):
                db.session.rollback(); flash("A patient and diagnosis are required.", "danger")
        return render_template("records/form.html", item=None, patients=Patient.query.order_by(Patient.last_name).all())

    @app.route("/records/<int:item_id>/edit", methods=["GET", "POST"])
    @roles_required("admin", "doctor")
    def record_edit(item_id):
        item = db.get_or_404(MedicalRecord, item_id)
        if request.method == "POST":
            try:
                item.patient_id = int(request.form["patient_id"])
                item.diagnosis = request.form["diagnosis"].strip()
                item.treatment = request.form.get("treatment") or None
                item.prescription = request.form.get("prescription") or None
                item.notes = request.form.get("notes") or None
                if not item.diagnosis: raise ValueError()
                db.session.commit(); flash("Medical record updated.", "success"); return redirect(url_for("records"))
            except (ValueError, KeyError):
                db.session.rollback(); flash("A patient and diagnosis are required.", "danger")
        return render_template("records/form.html", item=item, patients=Patient.query.order_by(Patient.last_name).all())

    @app.post("/records/<int:item_id>/delete")
    @roles_required("admin")
    def record_delete(item_id):
        db.session.delete(db.get_or_404(MedicalRecord, item_id)); db.session.commit()
        flash("Medical record deleted.", "info"); return redirect(url_for("records"))

    @app.route("/users")
    @roles_required("admin")
    def users():
        return render_template("users/index.html", users=User.query.order_by(User.created_at.desc()).all())

    @app.route("/users/new", methods=["GET", "POST"])
    @roles_required("admin")
    def user_new():
        if request.method == "POST":
            username = request.form.get("username", "").strip().lower()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if not request.form.get("full_name", "").strip() or not username or len(password) < 10:
                flash("Name, username, and a password of at least 10 characters are required.", "danger")
            elif User.query.filter(or_(User.username == username, User.email == email)).first():
                flash("Username or email already exists.", "danger")
            else:
                user = User(full_name=request.form["full_name"].strip(), username=username, email=email or None,
                    role=request.form.get("role") if request.form.get("role") in ("admin", "clerk", "doctor") else "clerk")
                user.set_password(password); db.session.add(user); db.session.commit()
                flash("Staff account created.", "success"); return redirect(url_for("users"))
        return render_template("users/form.html")

    @app.post("/users/<int:user_id>/delete")
    @roles_required("admin")
    def user_delete(user_id):
        user = db.get_or_404(User, user_id)
        if user.id == current_user.id:
            flash("You cannot delete the account you are currently using.", "warning")
            return redirect(url_for("users"))
        if user.role == "admin" and User.query.filter_by(role="admin", is_active=True).count() <= 1:
            flash("The last active administrator cannot be deleted.", "warning")
            return redirect(url_for("users"))
        # Preserve clinical history while removing the staff account.
        MedicalRecord.query.filter_by(author_id=user.id).update(
            {MedicalRecord.author_id: None}, synchronize_session=False
        )
        Appointment.query.filter_by(assigned_doctor_id=user.id).update(
            {Appointment.assigned_doctor_id: None}, synchronize_session=False
        )
        db.session.delete(user)
        db.session.commit()
        flash("Staff account deleted. Existing clinical records were retained.", "success")
        return redirect(url_for("users"))

    @app.post("/users/<int:user_id>/toggle")
    @roles_required("admin")
    def user_toggle(user_id):
        user = db.get_or_404(User, user_id)
        if user.id == current_user.id:
            flash("You cannot deactivate your own account.", "warning")
        else:
            user.is_active = not user.is_active; db.session.commit()
            flash("Account status updated.", "success")
        return redirect(url_for("users"))

    @app.errorhandler(403)
    def forbidden(_):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_):
        return render_template("errors/404.html"), 404

    @app.cli.command("create-admin")
    @click.option("--username", prompt=True)
    @click.option("--full-name", prompt=True)
    @click.option("--email", prompt="Email", default="")
    @click.password_option()
    def create_admin(username, full_name, email, password):
        """Create the first administrator account."""
        if User.query.filter_by(username=username.lower()).first():
            raise click.ClickException("That username already exists.")
        user = User(username=username.lower(), full_name=full_name, email=email or None, role="admin")
        user.set_password(password); db.session.add(user); db.session.commit()
        click.echo("Administrator account created.")

    return app

app = create_app()

if __name__ == "__main__":
    app.run()
