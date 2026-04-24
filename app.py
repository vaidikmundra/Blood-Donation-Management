import os
import sqlite3
from functools import wraps
from datetime import datetime

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "blood_bank.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = "pu-blood-bank-secure-key"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(**kwargs)

    return wrapped_view


def admin_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if session.get("role") != "admin":
            flash("Admin access is required for this action.", "warning")
            return redirect(url_for("dashboard"))
        return view(**kwargs)

    return wrapped_view


def init_db():
    db = get_db()
    schema_path = os.path.join(BASE_DIR, "schema.sql")
    with open(schema_path, "r", encoding="utf-8") as f:
        db.executescript(f.read())

    admin_hash = generate_password_hash("admin123")
    user_hash = generate_password_hash("user123")

    db.execute(
        "INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        ("admin", admin_hash, "admin"),
    )
    db.execute(
        "INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        ("staff", user_hash, "user"),
    )

    seed_path = os.path.join(BASE_DIR, "seed_data.sql")
    with open(seed_path, "r", encoding="utf-8") as f:
        db.executescript(f.read())

    db.commit()


@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/init-db")
def initialize_database():
    init_db()
    return "Database initialized with sample dataset. Login with admin/admin123 or staff/user123."


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        user = get_db().execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    stats = {
        "total_donors": db.execute("SELECT COUNT(*) AS c FROM donors").fetchone()["c"],
        "total_inventory_units": db.execute(
            "SELECT COALESCE(SUM(units_available), 0) AS u FROM blood_inventory"
        ).fetchone()["u"],
        "pending_requests": db.execute(
            "SELECT COUNT(*) AS c FROM blood_requests WHERE status = 'Pending'"
        ).fetchone()["c"],
        "approved_requests": db.execute(
            "SELECT COUNT(*) AS c FROM blood_requests WHERE status = 'Approved'"
        ).fetchone()["c"],
    }

    low_stock = db.execute(
        "SELECT blood_group, units_available FROM blood_inventory WHERE units_available < 10 ORDER BY units_available ASC"
    ).fetchall()
    recent_requests = db.execute(
        """
        SELECT br.id, br.patient_name, br.blood_group, br.units_requested, br.status, br.request_date
        FROM blood_requests br
        ORDER BY br.request_date DESC
        LIMIT 5
        """
    ).fetchall()

    return render_template(
        "dashboard.html", stats=stats, low_stock=low_stock, recent_requests=recent_requests
    )


@app.route("/donors")
@login_required
def donors():
    donors_data = get_db().execute(
        "SELECT * FROM donors ORDER BY donation_date DESC, full_name ASC"
    ).fetchall()
    return render_template("donors.html", donors=donors_data)


@app.route("/donors/add", methods=["POST"])
@login_required
@admin_required
def add_donor():
    db = get_db()
    db.execute(
        """
        INSERT INTO donors (full_name, age, gender, blood_group, phone, email, city, donation_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            request.form["full_name"],
            int(request.form["age"]),
            request.form["gender"],
            request.form["blood_group"],
            request.form["phone"],
            request.form["email"],
            request.form["city"],
            request.form["donation_date"],
        ),
    )
    db.commit()
    flash("Donor added successfully.", "success")
    return redirect(url_for("donors"))


@app.route("/donors/<int:donor_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_donor(donor_id):
    db = get_db()
    db.execute("DELETE FROM donors WHERE id = ?", (donor_id,))
    db.commit()
    flash("Donor deleted.", "success")
    return redirect(url_for("donors"))


@app.route("/inventory")
@login_required
def inventory():
    inventory_data = get_db().execute(
        "SELECT * FROM blood_inventory ORDER BY blood_group ASC"
    ).fetchall()
    return render_template("inventory.html", inventory=inventory_data)


@app.route("/inventory/update/<int:item_id>", methods=["POST"])
@login_required
@admin_required
def update_inventory(item_id):
    units = int(request.form["units_available"])
    get_db().execute(
        "UPDATE blood_inventory SET units_available = ?, last_updated = ? WHERE id = ?",
        (units, datetime.now().strftime("%Y-%m-%d"), item_id),
    )
    get_db().commit()
    flash("Inventory updated successfully.", "success")
    return redirect(url_for("inventory"))


@app.route("/requests")
@login_required
def requests_page():
    requests_data = get_db().execute(
        "SELECT * FROM blood_requests ORDER BY request_date DESC"
    ).fetchall()
    return render_template("requests.html", requests=requests_data)


@app.route("/requests/add", methods=["POST"])
@login_required
def add_request():
    db = get_db()
    db.execute(
        """
        INSERT INTO blood_requests (patient_name, hospital_name, blood_group, units_requested, contact_number, status, request_date)
        VALUES (?, ?, ?, ?, ?, 'Pending', ?)
        """,
        (
            request.form["patient_name"],
            request.form["hospital_name"],
            request.form["blood_group"],
            int(request.form["units_requested"]),
            request.form["contact_number"],
            datetime.now().strftime("%Y-%m-%d"),
        ),
    )
    db.commit()
    flash("Blood request submitted.", "success")
    return redirect(url_for("requests_page"))


@app.route("/requests/<int:request_id>/status", methods=["POST"])
@login_required
@admin_required
def update_request_status(request_id):
    new_status = request.form["status"]
    get_db().execute(
        "UPDATE blood_requests SET status = ? WHERE id = ?",
        (new_status, request_id),
    )
    get_db().commit()
    flash("Request status updated.", "success")
    return redirect(url_for("requests_page"))


@app.route("/users")
@login_required
@admin_required
def users():
    user_rows = get_db().execute(
        "SELECT id, username, role, created_at FROM users ORDER BY created_at DESC"
    ).fetchall()
    return render_template("users.html", users=user_rows)


@app.route("/users/add", methods=["POST"])
@login_required
@admin_required
def add_user():
    username = request.form["username"].strip()
    password = request.form["password"]
    role = request.form["role"]
    password_hash = generate_password_hash(password)

    db = get_db()
    existing = db.execute(
        "SELECT id FROM users WHERE username = ?", (username,)
    ).fetchone()
    if existing:
        flash("Username already exists.", "warning")
        return redirect(url_for("users"))

    db.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),
    )
    db.commit()
    flash("User created successfully.", "success")
    return redirect(url_for("users"))


if __name__ == "__main__":
    app.run(debug=True)
