import json
import os
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from database import get_db_connection, init_db
from health_bot import generate_bot_reply

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "karnataka-gov-health-locator-secret-key-change-in-prod")

DB_PATH = "health_locator.db"

# Initialize SQLite database on startup
init_db()


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "admin_id" not in session:
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated_function


def format_hospital(row):
    item = dict(row)
    item["facilities"] = json.loads(item["facilities_json"])
    item["free_services"] = json.loads(item["free_services_json"])
    return item


# -------------------- PUBLIC ROUTES --------------------

@app.route("/")
def index():
    conn = get_db_connection()
    districts = conn.execute("SELECT * FROM districts WHERE is_active = 1 ORDER BY name ASC").fetchall()
    conn.close()
    return render_template("index.html", districts=[dict(d) for d in districts])


@app.route("/hospital/<int:hospital_id>")
def hospital_detail(hospital_id):
    conn = get_db_connection()
    row = conn.execute("""
        SELECT h.*, d.name AS district_name
        FROM hospitals h
        JOIN districts d ON h.district_id = d.id
        WHERE h.id = ?
    """, (hospital_id,)).fetchone()

    if not row:
        conn.close()
        return "Hospital not found", 404

    hospital = format_hospital(row)

    # Fetch blood banks in the same district for quick reference
    banks = conn.execute("""
        SELECT * FROM blood_banks WHERE district_id = ?
    """, (hospital["district_id"],)).fetchall()
    conn.close()

    return render_template("hospital_detail.html", hospital=hospital, nearby_banks=[dict(b) for b in banks])


# -------------------- PUBLIC JSON APIS --------------------

@app.route("/api/districts")
def api_districts():
    conn = get_db_connection()
    districts = conn.execute("SELECT * FROM districts WHERE is_active = 1 ORDER BY name ASC").fetchall()
    conn.close()
    return jsonify([dict(d) for d in districts])


@app.route("/api/hospitals")
def api_hospitals():
    district_id = request.args.get("district_id", "").strip()
    category = request.args.get("category", "").strip()
    facility = request.args.get("facility", "").strip()
    search = request.args.get("q", "").strip().lower()

    query = """
        SELECT h.*, d.name AS district_name
        FROM hospitals h
        JOIN districts d ON h.district_id = d.id
        WHERE 1=1
    """
    params = []

    if district_id:
        query += " AND h.district_id = ?"
        params.append(district_id)
    if category:
        query += " AND h.category = ?"
        params.append(category)
    if search:
        query += " AND (LOWER(h.name) LIKE ? OR LOWER(h.address) LIKE ? OR LOWER(h.facilities_json) LIKE ?)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term, like_term])

    query += " ORDER BY h.id ASC"

    conn = get_db_connection()
    rows = conn.execute(query, params).fetchall()
    conn.close()

    hospitals = []
    for r in rows:
        h = format_hospital(r)
        if facility:
            if not any(facility.lower() in f.lower() for f in h["facilities"]):
                continue
        hospitals.append(h)

    return jsonify(hospitals)


@app.route("/api/blood-banks")
def api_blood_banks():
    district_id = request.args.get("district_id", "").strip()
    blood_group = request.args.get("blood_group", "").strip()
    search = request.args.get("q", "").strip().lower()

    query = """
        SELECT b.*, d.name AS district_name
        FROM blood_banks b
        JOIN districts d ON b.district_id = d.id
        WHERE 1=1
    """
    params = []

    if district_id:
        query += " AND b.district_id = ?"
        params.append(district_id)
    if search:
        query += " AND (LOWER(b.name) LIKE ? OR LOWER(b.address) LIKE ?)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term])

    conn = get_db_connection()
    banks = conn.execute(query, params).fetchall()

    results = []
    for b in banks:
        bank_dict = dict(b)
        stock_rows = conn.execute("""
            SELECT blood_group, units_available, is_verified, verification_source, last_updated
            FROM blood_stock
            WHERE blood_bank_id = ?
            ORDER BY id ASC
        """, (bank_dict["id"],)).fetchall()
        stock_list = [dict(s) for s in stock_rows]

        if blood_group:
            matching = [s for s in stock_list if s["blood_group"] == blood_group]
            if not matching:
                continue

        bank_dict["stock"] = stock_list
        results.append(bank_dict)

    conn.close()
    return jsonify(results)


@app.route("/api/map-markers")
def api_map_markers():
    conn = get_db_connection()
    hospitals = [
        dict(r) for r in conn.execute("""
            SELECT h.id, h.name, h.category, h.address, h.phone,
                   h.latitude, h.longitude, d.name AS district_name
            FROM hospitals h
            LEFT JOIN districts d ON h.district_id = d.id
            WHERE h.latitude IS NOT NULL AND h.longitude IS NOT NULL
              AND h.latitude != 0 AND h.longitude != 0
            ORDER BY h.id ASC
        """).fetchall()
    ]

    blood_banks = [
        dict(r) for r in conn.execute("""
            SELECT b.id, b.name, b.ownership, b.address, b.phone,
                   b.latitude, b.longitude, d.name AS district_name
            FROM blood_banks b
            LEFT JOIN districts d ON b.district_id = d.id
            WHERE b.latitude IS NOT NULL AND b.longitude IS NOT NULL
              AND b.latitude != 0 AND b.longitude != 0
            ORDER BY b.id ASC
        """).fetchall()
    ]
    conn.close()

    return jsonify({"hospitals": hospitals, "blood_banks": blood_banks})


# -------------------- ADMIN AUTHENTICATION & DASHBOARD --------------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()
        admin = conn.execute("SELECT * FROM admins WHERE username = ?", (username,)).fetchone()
        conn.close()

        if admin and check_password_hash(admin["password_hash"], password):
            session["admin_id"] = admin["id"]
            session["admin_username"] = admin["username"]
            return redirect(url_for("admin_dashboard"))
        else:
            flash("Invalid username or password.", "danger")

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/admin")
@login_required
def admin_dashboard():
    conn = get_db_connection()
    districts = [dict(d) for d in conn.execute("SELECT * FROM districts ORDER BY name ASC").fetchall()]
    hospitals = [format_hospital(h) for h in conn.execute("""
        SELECT h.*, d.name AS district_name FROM hospitals h
        JOIN districts d ON h.district_id = d.id ORDER BY h.id DESC
    """).fetchall()]

    banks_raw = conn.execute("""
        SELECT b.*, d.name AS district_name FROM blood_banks b
        JOIN districts d ON b.district_id = d.id ORDER BY b.id DESC
    """).fetchall()

    blood_banks = []
    for b in banks_raw:
        bd = dict(b)
        bd["stock"] = [dict(s) for s in conn.execute(
            "SELECT * FROM blood_stock WHERE blood_bank_id = ? ORDER BY id ASC", (bd["id"],)
        ).fetchall()]
        blood_banks.append(bd)

    conn.close()
    return render_template(
        "admin_dashboard.html",
        districts=districts,
        hospitals=hospitals,
        blood_banks=blood_banks
    )


# -------------------- ADMIN CRUD ROUTES --------------------

@app.route("/admin/district/add", methods=["POST"])
@login_required
def add_district():
    name = request.form.get("name", "").strip()
    lat = float(request.form.get("center_lat", 12.9716))
    lng = float(request.form.get("center_lng", 77.5946))

    if name:
        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO districts (name, center_lat, center_lng, zoom_level, is_active) VALUES (?, ?, ?, 10, 1)",
                (name, lat, lng)
            )
            conn.commit()
            flash(f"District '{name}' added successfully.", "success")
        except Exception as e:
            flash(f"Could not add district: {e}", "danger")
        finally:
            conn.close()
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/hospital/save", methods=["POST"])
@login_required
def save_hospital():
    hospital_id = request.form.get("hospital_id")
    district_id = int(request.form.get("district_id"))
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    address = request.form.get("address", "").strip()
    pincode = request.form.get("pincode", "").strip()
    phone = request.form.get("phone", "").strip() or "Not publicly listed (Verify at facility)"
    email = request.form.get("email", "").strip()
    latitude = float(request.form.get("latitude"))
    longitude = float(request.form.get("longitude"))
    schemes_supported = request.form.get("schemes_supported", "").strip()
    notes = request.form.get("notes", "").strip()
    is_sample_data = 1 if request.form.get("is_sample_data") == "on" else 0

    facilities_raw = request.form.get("facilities", "")
    facilities_list = [f.strip() for f in facilities_raw.split(",") if f.strip()]

    free_services = {
        "Free Consultation": request.form.get("srv_consultation") == "on",
        "Medicines": request.form.get("srv_medicines") == "on",
        "Diagnostic Tests": request.form.get("srv_diagnostics") == "on",
        "Hospital Admission": request.form.get("srv_admission") == "on",
        "Surgery": request.form.get("srv_surgery") == "on",
        "Emergency Services": request.form.get("srv_emergency") == "on",
    }

    conn = get_db_connection()
    if hospital_id:
        conn.execute("""
            UPDATE hospitals SET
                district_id=?, name=?, category=?, address=?, pincode=?, phone=?, email=?,
                latitude=?, longitude=?, facilities_json=?, free_services_json=?,
                schemes_supported=?, notes=?, is_sample_data=?
            WHERE id=?
        """, (
            district_id, name, category, address, pincode, phone, email,
            latitude, longitude, json.dumps(facilities_list), json.dumps(free_services),
            schemes_supported, notes, is_sample_data, int(hospital_id)
        ))
        flash("Hospital updated successfully.", "success")
    else:
        conn.execute("""
            INSERT INTO hospitals (
                district_id, name, category, address, pincode, phone, email,
                latitude, longitude, facilities_json, free_services_json,
                schemes_supported, notes, is_sample_data
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            district_id, name, category, address, pincode, phone, email,
            latitude, longitude, json.dumps(facilities_list), json.dumps(free_services),
            schemes_supported, notes, is_sample_data
        ))
        flash("New government hospital added.", "success")

    conn.commit()
    conn.close()
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/hospital/delete/<int:hospital_id>", methods=["POST"])
@login_required
def delete_hospital(hospital_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM hospitals WHERE id = ?", (hospital_id,))
    conn.commit()
    conn.close()
    flash("Hospital record deleted.", "warning")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/blood-bank/save", methods=["POST"])
@login_required
def save_blood_bank():
    bank_id = request.form.get("bank_id")
    district_id = int(request.form.get("district_id"))
    name = request.form.get("name", "").strip()
    ownership = request.form.get("ownership", "Government").strip()
    address = request.form.get("address", "").strip()
    phone = request.form.get("phone", "").strip() or "Not publicly listed (Check eRaktKosh)"
    latitude = float(request.form.get("latitude"))
    longitude = float(request.form.get("longitude"))
    is_sample_data = 1 if request.form.get("is_sample_data") == "on" else 0

    conn = get_db_connection()
    if bank_id:
        conn.execute("""
            UPDATE blood_banks SET
                district_id=?, name=?, ownership=?, address=?, phone=?,
                latitude=?, longitude=?, is_sample_data=?
            WHERE id=?
        """, (district_id, name, ownership, address, phone, latitude, longitude, is_sample_data, int(bank_id)))
        flash("Blood bank updated.", "success")
    else:
        cursor = conn.execute("""
            INSERT INTO blood_banks (
                district_id, name, ownership, address, phone,
                latitude, longitude, eraktkosh_listed, is_sample_data
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)
        """, (district_id, name, ownership, address, phone, latitude, longitude, is_sample_data))
        new_id = cursor.lastrowid
        for bg in ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]:
            conn.execute("""
                INSERT INTO blood_stock (blood_bank_id, blood_group, units_available, is_verified, verification_source)
                VALUES (?, ?, NULL, 0, 'Pending verification')
            """, (new_id, bg))
        flash("Blood bank added with unverified stock placeholders.", "success")

    conn.commit()
    conn.close()
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/blood-bank/<int:bank_id>/stock", methods=["POST"])
@login_required
def update_blood_stock(bank_id):
    source = request.form.get("verification_source", "").strip()
    is_verified = 1 if (request.form.get("is_verified") == "on" and source) else 0
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M IST")

    conn = get_db_connection()
    for bg in ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]:
        raw_val = request.form.get(f"units_{bg}", "").strip()
        units = int(raw_val) if (raw_val.isdigit() and is_verified) else None
        conn.execute("""
            UPDATE blood_stock
            SET units_available = ?, is_verified = ?, verification_source = ?, last_updated = ?
            WHERE blood_bank_id = ? AND blood_group = ?
        """, (
            units,
            is_verified,
            source if is_verified else "Unverified — Call Blood Bank / Check eRaktKosh",
            now_str if is_verified else None,
            bank_id,
            bg
        ))
    conn.commit()
    conn.close()
    flash("Blood stock verification status updated.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/blood-bank/delete/<int:bank_id>", methods=["POST"])
@login_required
def delete_blood_bank(bank_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM blood_banks WHERE id = ?", (bank_id,))
    conn.commit()
    conn.close()
    flash("Blood bank deleted.", "warning")
    return redirect(url_for("admin_dashboard"))


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    lat = data.get("lat")
    lng = data.get("lng")
    lang = data.get("lang", "en")

    if not message:
        return jsonify({"reply": "Please type a symptom, taluk, or question.", "emergency": False, "hospitals": []})

    try:
        result = generate_bot_reply(
            db_path=DB_PATH,
            message=message,
            user_lat=lat,
            user_lng=lng,
            lang=lang,
        )
        return jsonify(result)
    except Exception as exc:
        return jsonify({"reply": f"Chat error: {exc}", "emergency": False, "hospitals": []}), 500


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)