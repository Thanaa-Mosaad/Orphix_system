from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, abort
)
from functools import wraps
from pathlib import Path
from datetime import date
import sqlite3
import sys
BASE_DIR = Path(__file__).resolve().parent
DATABASE_FOLDER = BASE_DIR / "backend file" / "database"
sys.path.insert(0, str(DATABASE_FOLDER))
import db
app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "system"),
    static_folder=str(BASE_DIR / "system"),
    static_url_path="/system"
)
app.secret_key = "orphix_secret_key_2026"

def current_user():
    user_id = session.get("user_id")

    if not user_id:
        return None

    return db.get_user(user_id)
@app.context_processor
def inject_user_account():

    user = current_user()

    is_admin = db.is_admin(user)

    employee_name = None

    if user and user.get("employee_id"):
        employee_name = db.get_employee_name(user["user_id"])

    if is_admin:
        account_name = "System Administrator"
        account_role = "System Administrator"
        account_initials = "AD"

    else:
        account_name = employee_name or "Employee"
        account_role = "Employee"

        if employee_name:
            first_name = employee_name.strip().split()[0]
            account_initials = first_name[:2].upper()
        else:
            account_initials = "EM"

    return {
        "account_name": account_name,
        "account_role": account_role,
        "account_initials": account_initials
    }

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not current_user():
            session.clear()
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper

def admin_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        user = current_user()

        if not user:
            session.clear()
            return redirect(url_for("login"))

        if not db.is_admin(user):
            abort(403)

        return function(*args, **kwargs)

    return wrapper

def get_employee_name(user):
    if not user:
        return "User"

    employee_id = user.get("employee_id")

    if employee_id is None:
        return "System Administrator"

    employee = db.get_employee(employee_id)

    if employee:
        return employee.get("name", "Employee")

    return "Employee"

def page_data():
    user = current_user()
    return {
    "current_user": user,
    "user": user,
    "employee_name": get_employee_name(user),
    "user_role": user.get("role") if user else None,
    "is_admin": db.is_admin(user)
}

def get_form_value(name):
    return request.form.get(name, "").strip()

def handle_database_error(error):
    flash(f"Operation failed: {error}", "error")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = get_form_value("email")
        password = request.form.get("password", "")

        user = db.verify_user_login(email, password)

        if user:
            session.clear()
            session["user_id"] = user["user_id"]
            session["role"] = user["role"]

            return redirect(url_for("dashboard"))

        flash(
            "Email or password is incorrect, or the account is inactive.",
            "error"
        )

    return render_template("2login.html")

    return render_template("2login.html")
@app.route("/check", methods=["GET", "POST"])
def check():

    # If an admin is already logged in, go directly to registration
    user = current_user()

    if user and db.is_admin(user):
        return redirect(url_for("add_system_user"))

    if request.method == "POST":

        email = get_form_value("admin_email")
        password = request.form.get("admin_password", "")

        # Verify admin credentials
        user = db.verify_user_login(email, password)

        if user and db.is_admin(user):

            # Start an authenticated admin session
            session.clear()

            session["user_id"] = user["user_id"]
            session["role"] = user["role"]

            flash("Admin verified successfully.", "success")

            return redirect(url_for("add_system_user"))

        flash(
            "Access denied. Only administrators can create accounts.",
            "error"
        )

    return render_template("check.html")
@app.route("/logout")
def logout():

    session.clear()
    session.modified = True

    response = redirect(url_for("home"))

    response.headers["Cache-Control"] = (
        "no-cache, no-store, must-revalidate"
    )
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"

    return response
@app.after_request
def prevent_cache(response):

    response.headers["Cache-Control"] = (
        "no-cache, no-store, must-revalidate"
    )

    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"

    return response

@app.errorhandler(403)
def forbidden(error):
    return "Access denied. You do not have permission to open this page.", 403

@app.errorhandler(404)
def not_found(error):
    return "The requested page or record was not found.", 404

@app.route("/dashboard")
@login_required
def dashboard():

    children = db.get_all_children()
    employees = db.get_all_employees()
    donations = db.get_all_donations()

    total_children = len(children)
    total_employees = len(employees)

    under_six = sum(1 for child in children if child["age"] < 6)
    from_six_to_twelve = sum(
        1 for child in children if 6 <= child["age"] <= 12
    )
    above_twelve = sum(1 for child in children if child["age"] > 12)

    total_donations = sum(
        float(donation["amount"] or 0)
        for donation in donations
    )

    latest_children = sorted(children,key=lambda child: child["child_id"],reverse=True)[:5]
    data = page_data()
    data.update({"children": children,"latest_children": latest_children,"total_children": total_children,"total_employees": total_employees,"total_donations": total_donations,"under_six": under_six,"from_six_to_twelve": from_six_to_twelve,"above_twelve": above_twelve})
    return render_template("dash.html", **data)

@app.route("/children")
@login_required

def children():

    search = request.args.get("search", "").strip()
    gender = request.args.get("gender", "").strip()
    filter_type = request.args.get("filter_type", "name")

    try:
        if filter_type == "age":
            age = int(search) if search else None

            all_children = db.search_children(
                age=age,
                gender=gender or None
            )

        else:
            all_children = db.search_children(
                name=search or None,
                gender=gender or None
            )

    except (ValueError, TypeError) as error:
        flash(str(error), "error")
        all_children = db.get_all_children()

    data = page_data()

    data.update({
        "children": all_children,
        "search": search,
        "gender": gender,
        "filter_type": filter_type,
        "age": request.args.get("age", ""),
        "age_min": request.args.get("age_min", ""),
        "age_max": request.args.get("age_max", ""),
        "room_num": request.args.get("room_num", ""),
        "employee_id": request.args.get("employee_id", "")
    })

    return render_template("child.html", **data)

@app.route("/children/add", methods=["GET", "POST"])
@login_required
def add_child():

    employees = db.get_all_employees()

    if request.method == "POST":
        try:
            db.add_child(
                name=get_form_value("name"),
                date_of_birth=get_form_value("date_of_birth"),
                admission_date=get_form_value("admission_date"),
                gender=get_form_value("gender"),
                room_num=get_form_value("room_num"),
                employee_id=get_form_value("employee_id"),
                chronic_diseases=get_form_value("chronic_diseases"),
                blood_type=get_form_value("blood_type"),
                checkup_date=get_form_value("checkup_date"),
                school_name=get_form_value("school_name"),
                academic_year=get_form_value("academic_year"),
                academic_level=get_form_value("academic_level")
            )

            flash("Child added successfully.")
            return redirect(url_for("children"))

        except (ValueError, sqlite3.Error) as error:
            handle_database_error(error)

    data = page_data()
    data.update({
        "employees": employees,
        "edit_mode": False,
        "view_mode": False
    })

    return render_template("childForm.html", **data)
@app.route("/children/<int:child_id>/edit", methods=["GET", "POST"])
@login_required
def edit_child(child_id):

    child = db.get_child(child_id)

    if not child:
        abort(404)

    employees = db.get_all_employees()

    if request.method == "POST":
        try:
            db.update_child(
                child_id,
                get_form_value("name"),
                get_form_value("date_of_birth"),
                get_form_value("admission_date"),
                get_form_value("gender"),
                get_form_value("room_num"),
                get_form_value("employee_id"),
                get_form_value("chronic_diseases"),
                get_form_value("blood_type"),
                get_form_value("checkup_date"),
                get_form_value("school_name"),
                get_form_value("academic_year"),
                get_form_value("academic_level")
            )

            flash("Child information updated successfully.")
            return redirect(url_for("children"))

        except (ValueError, sqlite3.Error) as error:
            handle_database_error(error)

    # Get updated child data
    child = db.get_child(child_id)

    data = page_data()
    data.update({
        "child": child,
        "employees": employees,
        "edit_mode": True,
        "view_mode": False
    })

    return render_template("childForm.html", **data)
@app.route("/children/view/<int:child_id>")
@login_required
def view_child(child_id):

    child = db.get_child(child_id)

    if not child:
        abort(404)

    employees = db.get_all_employees()

    data = page_data()
    data.update({
        "child": child,
        "employees": employees,
        "edit_mode": True,
        "view_mode": True
    })

    return render_template("childForm.html", **data)
@app.route("/children/<int:child_id>/delete", methods=["POST"])
@login_required
def delete_child(child_id):

    try:
        db.delete_child(child_id)
        flash("Child deleted successfully.")

    except sqlite3.Error as error:
        handle_database_error(error)

    return redirect(url_for("children"))

@app.route("/employees")
@admin_required
def employees():

    search = request.args.get("search", "").strip()
    if search:
        employee_list = db.search_employees(
    employee_id=search,
    name=search,
    phone=search,
    job_title=search
)
    else:
        employee_list = db.get_all_employees()

    data = page_data()
    data.update({"employees": employee_list,"search": search})
    return render_template("employ.html", **data)

@app.route("/employees/add", methods=["GET", "POST"])
@admin_required
def add_employee():

    if request.method == "POST":
        try:
            db.add_employee(get_form_value("name"),get_form_value("phone"),get_form_value("job_title") )
            flash("Employee added successfully.")
            return redirect(url_for("employees"))

        except sqlite3.Error as error:
            handle_database_error(error)

    return render_template("employForm.html", **page_data())

@app.route("/employees/<int:employee_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_employee(employee_id):
    employee = db.get_employee(employee_id)

    if not employee:
        abort(404)
    if request.method == "POST":
        try:
            db.update_employee(employee_id, get_form_value("name"),get_form_value("phone"),get_form_value("job_title"))
            flash("Employee updated successfully.")
            return redirect(url_for("employees"))

        except sqlite3.Error as error:
            handle_database_error(error)

    data = page_data()
    data["employee"] = employee

    return render_template("employForm.html", **data)

@app.route("/employees/<int:employee_id>/delete", methods=["POST"])
@admin_required
def delete_employee(employee_id):

    try:
        db.delete_employee(employee_id)
        flash("Employee deleted successfully.")

    except sqlite3.Error as error:
        handle_database_error(error)

    return redirect(url_for("employees"))

@app.route("/donors")
@login_required
def donors():

    search = request.args.get("search", "").strip()
    if search:
        donor_list = db.search_donors(name=search, phone=search)
    else:
        donor_list = db.get_all_donors()
    data = page_data()
    data.update({"donors": donor_list,"search": search})
    return render_template("donors.html", **data)

@app.route("/donors/add", methods=["GET", "POST"])
@login_required
def add_donor():

    if request.method == "POST":
        try:
            name = get_form_value("name")
            phone = get_form_value("phone")
            amount = float(get_form_value("amount"))
            donation_date = get_form_value("donation_date")

            if amount <= 0:
                raise ValueError("Donation amount must be greater than zero.")

            db.add_donor(name, phone, amount, donation_date)

            flash("Donor and donation added successfully.")
            return redirect(url_for("donors"))

        except (ValueError, sqlite3.Error) as error:
            handle_database_error(error)

    return render_template("donorForm.html", **page_data())
@app.route("/donors/<int:donor_id>/edit", methods=["GET", "POST"])
@login_required
def edit_donor(donor_id):

    donor = db.get_donor_edit_data(donor_id)

    if not donor:
        abort(404)

    if request.method == "POST":
        try:
            name = get_form_value("name")
            phone = get_form_value("phone")
            amount = float(get_form_value("amount"))
            donation_date = get_form_value("donation_date")

            if amount <= 0:
                raise ValueError(
                    "Donation amount must be greater than zero."
                )

            db.update_donor_and_donation(
                donor_id,
                name,
                phone,
                amount,
                donation_date
            )

            flash("Donor and donation updated successfully.")

            return redirect(url_for("donors"))

        except (ValueError, sqlite3.Error) as error:
            handle_database_error(error)

    data = page_data()
    data["donor"] = donor
    data["edit_mode"] = True

    return render_template("donorForm.html", **data)

@app.route("/donors/<int:donor_id>/delete", methods=["POST"])
@login_required
def delete_donor(donor_id):

    try:
        db.delete_donor(donor_id)
        flash("Donor deleted successfully.")

    except sqlite3.Error as error:
        handle_database_error(error)

    return redirect(url_for("donors"))

@app.route("/donations")
@login_required
def donations():

    donations_list = db.get_all_donations()

    data = page_data()
    data.update({"donations": donations_list,"donors": db.get_all_donors() })

    return render_template("donation.html", **data)

@app.route("/donations/add", methods=["GET", "POST"])
@login_required
def add_donation():

    donors_list = db.get_all_donors()

    if request.method == "POST":
        try:
            amount = float(get_form_value("amount"))

            if amount <= 0:
                raise ValueError("Donation amount must be greater than zero.")

            db.add_donation(
                get_form_value("donor_id"), amount,get_form_value("donation_date")
            )

            flash("Donation added successfully.")
            return redirect(url_for("donations"))

        except (ValueError, sqlite3.Error) as error:
            handle_database_error(error)

    data = page_data()
    data["donors"] = donors_list

    return render_template("donatForm.html", **data)

@app.route("/donations/<int:donation_id>/edit", methods=["GET", "POST"])
@login_required
def edit_donation(donation_id):

    donation = db.get_donation(donation_id)

    if not donation:
        abort(404)

    if request.method == "POST":
        try:
            amount = float(get_form_value("amount"))

            if amount <= 0:
                raise ValueError("Donation amount must be greater than zero.")

            db.update_donation( donation_id, get_form_value("donor_id"), amount,get_form_value("donation_date"))
            flash("Donation updated successfully.")
            return redirect(url_for("donations"))

        except (ValueError, sqlite3.Error) as error:
            handle_database_error(error)

    data = page_data()
    data.update({
        "donation": donation, "donors": db.get_all_donors()
    })

    return render_template("donatForm.html", **data)

@app.route("/donations/<int:donation_id>/delete", methods=["POST"])
@login_required
def delete_donation(donation_id):

    try:
        db.delete_donation(donation_id)
        flash("Donation deleted successfully.")

    except sqlite3.Error as error:
        handle_database_error(error)

    return redirect(url_for("donations"))

@app.route("/health")
@login_required
def health():

    health_records = db.get_all_health()

    data = page_data()
    data["health_records"] = health_records

    return render_template("health.html", **data)


@app.route("/health/<int:health_id>/edit", methods=["POST"])
@login_required
def edit_health(health_id):

    record = db.get_health(health_id)

    if not record:
        abort(404)

    try:
        db.update_health( health_id, get_form_value("child_id"), get_form_value("chronic_diseases"),  get_form_value("blood_type"), get_form_value("checkup_date") )
        flash("Health record updated successfully.")

    except sqlite3.Error as error:
        handle_database_error(error)

    return redirect(url_for("health"))


@app.route("/health/<int:health_id>/delete", methods=["POST"])
@login_required
def delete_health(health_id):

    try:
        db.delete_health(health_id)
        flash("Health record deleted successfully.")

    except sqlite3.Error as error:
        handle_database_error(error)

    return redirect(url_for("health"))

@app.route("/education")
@login_required
def education():

    education_records = db.get_all_education()

    data = page_data()
    data.update({
        "education_records": education_records,
        "children": db.get_all_children()
    })

    return render_template("education.html", **data)

@app.route("/education/<int:education_id>/edit", methods=["POST"])
@login_required
def edit_education(education_id):

    record = db.get_education(education_id)

    if not record:
        abort(404)

    try:
        db.update_education( education_id, get_form_value("child_id"), get_form_value("school_name"), get_form_value("academic_year"),get_form_value("academic_level") )
        flash("Education record updated successfully.")

    except sqlite3.Error as error:
        handle_database_error(error)

    return redirect(url_for("education"))


@app.route("/education/<int:education_id>/delete", methods=["POST"])
@login_required
def delete_education(education_id):

    try:
        db.delete_education(education_id)
        flash("Education record deleted successfully.")

    except sqlite3.Error as error:
        handle_database_error(error)

    return redirect(url_for("education"))

@app.route("/user-management")
@admin_required
def user_management():

    search = request.args.get("search", "").strip()

    if search:
        users = db.search_users(
            user_id=search,
            email=search,
            role=search
        )
    else:
        users = db.get_all_users()

    data = page_data()
    data.update({
        "users": users,
        "search": search
    })

    return render_template("userManagment.html", **data)

@app.route("/users/add", methods=["GET", "POST"])
@admin_required
def add_system_user():

    employees = db.get_all_employees()

    if request.method == "POST":

        try:

            employee_id = get_form_value("employee_id")

            if not employee_id:
                raise ValueError("Please select an employee.")

            employee = db.get_employee(employee_id)

            if not employee:
                raise ValueError("Employee ID does not exist.")

            db.add_user(
                employee["name"],
                get_form_value("email"),
                request.form.get("password", ""),
                request.form.get("confirm_password", ""),
                get_form_value("role"),
                get_form_value("is_active")
            )

            flash("User account created successfully.", "success")

            return redirect(url_for("user_management"))

        except (ValueError, sqlite3.Error) as error:

            handle_database_error(error)

    data = page_data()
    data["employees"] = employees

    return render_template("register.html", **data)
@app.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_system_user(user_id):

    user = db.get_user(user_id)

    if not user:
        abort(404)

    employees = db.get_all_employees()

    if request.method == "POST":

        try:
            db.update_user(
                user_id,
                get_form_value("employee_id"),
                get_form_value("email"),
                request.form.get("password", ""),
                request.form.get("confirm_password", ""),
                get_form_value("role"),
                get_form_value("is_active")
            )

            flash("User account updated successfully.", "success")
            return redirect(url_for("user_management"))

        except (ValueError, sqlite3.Error) as error:
            handle_database_error(error)

            user = db.get_user(user_id)

    data = page_data()
    data.update({
        "user": user,
        "employees": employees
    })

    return render_template("editUser.html", **data)

@app.route("/users/<int:user_id>/delete", methods=["POST"])
@admin_required
def delete_system_user(user_id):

    if user_id == session.get("user_id"):
        flash("You cannot delete the account you are currently using.")
        return redirect(url_for("user_management"))

    user = db.get_user(user_id)

    if not user:
        abort(404)

    try:
        db.delete_user(user_id)
        flash("User account deleted successfully.")

    except sqlite3.Error as error:
        handle_database_error(error)

    return redirect(url_for("user_management"))

if __name__ == "__main__":
    app.run(debug=True)