# dashboard.py
import os
from apscheduler.schedulers.background import BackgroundScheduler
from modules.alerts import send_email
import atexit
import csv
import io
from flask import Flask, jsonify, render_template, request, redirect, url_for, send_from_directory, send_file
from flask_cors       import CORS
from flask_login      import login_required, login_user, logout_user, current_user
from werkzeug.utils import secure_filename
from modules.database import (get_latest_readings, get_all_alerts, 
                               init_db, get_all_users, add_user, delete_user,
                               get_readings_by_period, get_alerts_by_period,
                               get_baby_profile, save_baby_profile,
                               get_all_contacts, add_contact,
                               delete_contact, update_contact)
from modules.auth     import login_manager, verify_login, create_default_admin
from modules.pdf_report import generate_report


ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


app = Flask(__name__)
app.secret_key = "babybreath_secret_2024"
CORS(app)

login_manager.init_app(app)
login_manager.login_view = "login_page"

# ── Auth Routes ───────────────────────────────────────────────
@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user     = verify_login(username, password)
        if user:
            login_user(user)
            return redirect(url_for("index"))
        return render_template("login.html", error="Wrong username or password")
    return render_template("login.html", error=None)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login_page"))

# ── Main Dashboard ────────────────────────────────────────────
@app.route("/")
@login_required
def index():
    return render_template("index.html", username=current_user.username)

# ── Admin Panel ───────────────────────────────────────────────
@app.route("/admin")
@login_required
def admin_panel():
    # Only admin can access this page
    if current_user.role != "admin":
        return redirect(url_for("index"))
    users = get_all_users()
    return render_template("admin.html", users=users, 
                           username=current_user.username)

@app.route("/admin/add_user", methods=["POST"])
@login_required
def admin_add_user():
    if current_user.role != "admin":
        return redirect(url_for("index"))
    username = request.form.get("username").strip()
    password = request.form.get("password").strip()
    role     = request.form.get("role", "parent")
    if username and password:
        success = add_user(username, password, role)
        if not success:
            users = get_all_users()
            return render_template("admin.html", users=users,
                                   username=current_user.username,
                                   error="Username already exists!")
    return redirect(url_for("admin_panel"))

@app.route("/admin/delete_user/<int:user_id>")
@login_required
def admin_delete_user(user_id):
    if current_user.role != "admin":
        return redirect(url_for("index"))
    # Prevent admin from deleting themselves
    if user_id != current_user.id:
        delete_user(user_id)
    return redirect(url_for("admin_panel"))

# ── Static Files ──────────────────────────────────────────────
@app.route("/photos/<path:filename>")
def photos(filename):
    photos_dir = os.path.join(app.root_path, "photos")
    return send_from_directory(photos_dir, filename)

# ── API Routes ────────────────────────────────────────────────
@app.route("/api/latest")
@login_required
def latest():
    readings = get_latest_readings(limit=1)
    if readings:
        r = readings[0]
        r["motion_detected"]    = bool(r["motion_detected"])
        r["vibration_detected"] = bool(r["vibration_detected"])
        r["timestamp"]          = str(r["timestamp"])
        return jsonify(r)
    return jsonify({})

@app.route("/api/history")
@login_required
def history():
    readings = get_latest_readings(limit=20)
    for r in readings:
        r["motion_detected"]    = bool(r["motion_detected"])
        r["vibration_detected"] = bool(r["vibration_detected"])
        r["timestamp"]          = str(r["timestamp"])
    return jsonify(readings)

# ── Alerts ────────────────────────────────────────────────────
@app.route("/alerts")
@login_required
def alert_history():
    alerts = get_all_alerts()
    for a in alerts:
        a["timestamp"] = str(a["timestamp"])
    return render_template("alerts.html", 
                           alerts=alerts,
                           username=current_user.username)

# ── PDF Reports ───────────────────────────────────────────────
@app.route("/report/<period>")
@login_required
def generate_pdf(period):
    days     = 1 if period == "daily" else 7
    readings = get_readings_by_period(days)
    alerts   = get_alerts_by_period(days)
    profile  = get_baby_profile()
    filename = generate_report(readings, alerts, profile, period)
    return send_file(filename, as_attachment=True,
                     download_name=f"babybreath_{period}_report.pdf")

# ── Emergency Contacts ─────────────────────────────────────────
@app.route("/contacts")
@login_required
def contacts():
    all_contacts = get_all_contacts()
    return render_template("contacts.html", contacts=all_contacts)

@app.route("/contacts/add", methods=["POST"])
@login_required
def add_contact_route():
    name     = request.form.get("name")
    phone    = request.form.get("phone")
    email    = request.form.get("email")
    relation = request.form.get("relation")
    add_contact(name, phone, email, relation)
    return redirect(url_for("contacts"))

@app.route("/contacts/delete/<int:contact_id>")
@login_required
def delete_contact_route(contact_id):
    delete_contact(contact_id)
    return redirect(url_for("contacts"))

# ── Baby Profile ──────────────────────────────────────────────
@app.route("/profile")
@login_required
def baby_profile_page():
    profile = get_baby_profile()
    return render_template("profile.html",
                           profile=profile,
                           username=current_user.username)

@app.route("/profile/save", methods=["POST"])
@login_required
def save_profile():
    name      = request.form.get("name", "").strip()
    birthdate = request.form.get("birthdate", "").strip()
    weight    = request.form.get("weight", "").strip()
    gender    = request.form.get("gender", "").strip()
    notes     = request.form.get("notes", "").strip()
    weight    = float(weight) if weight else None
    birthdate = birthdate if birthdate else None

    # Handle photo upload
    photo_filename = None
    if "photo" in request.files:
        file = request.files["photo"]
        if file and file.filename != "" and allowed_file(file.filename):
            filename   = secure_filename(file.filename)
            photos_dir = os.path.join(app.root_path, "photos")
            os.makedirs(photos_dir, exist_ok=True)
            file.save(os.path.join(photos_dir, filename))
            photo_filename = filename
            print(f"  [PHOTO] Saved: {filename}")
        else:
            print("  [PHOTO] No valid file uploaded")

    save_baby_profile(name, birthdate, weight, gender, notes, photo_filename)
    return redirect(url_for("baby_profile_page"))

# ── Sleep Pattern API ─────────────────────────────────────────
@app.route("/api/sleep")
@login_required
def sleep_pattern():
    readings = get_latest_readings(limit=60)
    for r in readings:
        r["motion_detected"]    = bool(r["motion_detected"])
        r["vibration_detected"] = bool(r["vibration_detected"])
        r["timestamp"]          = str(r["timestamp"])
    return jsonify(readings)

# ── Sleep Pattern Page ────────────────────────────────────────
@app.route("/sleep")
@login_required
def sleep_page():
    return render_template("sleep.html", username=current_user.username)

# ── Auto Daily Report ─────────────────────────────────────────
def send_daily_report_email():
    """Runs every day at 8:00 AM — generates PDF and emails it"""
    print("  [SCHEDULER] Generating and sending daily report...")
    try:
        readings = get_readings_by_period(1)
        alerts   = get_alerts_by_period(1)
        profile  = get_baby_profile()
        filename = generate_report(readings, alerts, profile, "daily")

        # Send email with PDF attached
        import smtplib
        from email.mime.multipart import MIMEMultipart
        from email.mime.text      import MIMEText
        from email.mime.base      import MIMEBase
        from email                import encoders
        import datetime

        EMAIL_SENDER   = "ali222fouani@gmail.com"
        EMAIL_PASSWORD = "djoa edkt dlwm eoli"
        EMAIL_RECEIVER = "mahdiayoub0@icloud.com"

        msg = MIMEMultipart()
        msg["From"]    = EMAIL_SENDER
        msg["To"]      = EMAIL_RECEIVER
        msg["Subject"] = f"BabyBreath Daily Report — {datetime.date.today().strftime('%B %d, %Y')}"

        body = (
            "Good morning!\n\n"
            "Please find attached your BabyBreath daily monitoring report.\n\n"
            "This report covers the last 24 hours of your baby's environment monitoring.\n\n"
            "— BabyBreath System"
        )
        msg.attach(MIMEText(body, "plain"))

        # Attach the PDF
        with open(filename, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename=babybreath_daily_report.pdf"
            )
            msg.attach(part)

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
        server.quit()
        print("  [SCHEDULER] Daily report emailed successfully!")

    except Exception as e:
        print(f"  [SCHEDULER] Failed to send daily report: {e}")


# Start the scheduler
scheduler = BackgroundScheduler()
scheduler.add_job(
    func    = send_daily_report_email,
    trigger = "cron",
    hour    = 8,
    minute  = 0,
    id      = "daily_report"
)
scheduler.start()
atexit.register(lambda: scheduler.shutdown())

# ── Export CSV ────────────────────────────────────────────────
@app.route("/export/csv")
@login_required
def export_csv():
    readings = get_readings_by_period(30)  # last 30 days

    output = io.StringIO()
    writer = csv.writer(output)

    # Header row
    writer.writerow([
        "ID", "Timestamp", "Temperature (C)", "Humidity (%)",
        "Air Quality", "Motion Detected", "Breathing Detected",
        "Health Score", "Alert Level", "Status"
    ])

    status_map = {0: "SAFE", 1: "WATCH", 2: "WARNING", 3: "DANGER"}

    for r in readings:
        writer.writerow([
            r.get("id", ""),
            str(r.get("timestamp", "")),
            r.get("temperature", ""),
            r.get("humidity", ""),
            "Good" if r.get("air_quality") == 0 else "Poor",
            "Yes" if r.get("motion_detected") else "No",
            "Yes" if r.get("vibration_detected") else "No",
            r.get("health_score", ""),
            r.get("alert_level", ""),
            status_map.get(r.get("alert_level", 0), "UNKNOWN")
        ])

    output.seek(0)
    import datetime
    filename = f"babybreath_data_{datetime.date.today()}.csv"

    return send_file(
        io.BytesIO(output.getvalue().encode("utf-8-sig")),  # utf-8-sig for Excel compatibility
        mimetype="text/csv",
        as_attachment=True,
        download_name=filename
    )

if __name__ == "__main__":
    init_db()
    create_default_admin()
    print("Dashboard running at: http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)