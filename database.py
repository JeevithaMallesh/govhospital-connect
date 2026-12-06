import json
import os
import sqlite3
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "health_locator.db")

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS districts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            center_lat REAL NOT NULL,
            center_lng REAL NOT NULL,
            zoom_level INTEGER NOT NULL DEFAULT 10,
            is_active INTEGER NOT NULL DEFAULT 1
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS hospitals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            district_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            address TEXT NOT NULL,
            pincode TEXT,
            phone TEXT NOT NULL,
            email TEXT,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            facilities_json TEXT NOT NULL,
            free_services_json TEXT NOT NULL,
            schemes_supported TEXT,
            notes TEXT,
            is_sample_data INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (district_id) REFERENCES districts (id) ON DELETE CASCADE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS blood_banks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            district_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            ownership TEXT NOT NULL DEFAULT 'Government',
            address TEXT NOT NULL,
            phone TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            eraktkosh_listed INTEGER NOT NULL DEFAULT 1,
            is_sample_data INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (district_id) REFERENCES districts (id) ON DELETE CASCADE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS blood_stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            blood_bank_id INTEGER NOT NULL,
            blood_group TEXT NOT NULL,
            units_available INTEGER,
            is_verified INTEGER NOT NULL DEFAULT 0,
            verification_source TEXT NOT NULL DEFAULT 'Unverified — Call Blood Bank / Check eRaktKosh',
            last_updated TEXT,
            FOREIGN KEY (blood_bank_id) REFERENCES blood_banks (id) ON DELETE CASCADE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
    """)

    existing_admin = cur.execute("SELECT id FROM admins WHERE username = ?", ("admin",)).fetchone()
    if not existing_admin:
        cur.execute(
            "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
            ("admin", generate_password_hash("Karnataka@123"))
        )

    if cur.execute("SELECT COUNT(*) AS cnt FROM districts").fetchone()["cnt"] == 0:
        cur.executemany(
            "INSERT INTO districts (name, center_lat, center_lng, zoom_level, is_active) VALUES (?, ?, ?, ?, 1)",
            [
                ("Hassan", 13.0033, 76.1004, 10),
                ("Ramanagara", 12.7150, 77.2810, 10),
            ]
        )

    conn.commit()

    hassan_row = cur.execute("SELECT id FROM districts WHERE name = 'Hassan'").fetchone()
    ramanagara_row = cur.execute("SELECT id FROM districts WHERE name = 'Ramanagara'").fetchone()
    hassan_id = hassan_row["id"] if hassan_row else 1
    ramanagara_id = ramanagara_row["id"] if ramanagara_row else 2

    if cur.execute("SELECT COUNT(*) AS cnt FROM hospitals").fetchone()["cnt"] == 0:
        district_free = {
            "Free Consultation": True,
            "Medicines": True,
            "Diagnostic Tests": True,
            "Hospital Admission": True,
            "Surgery": True,
            "Emergency Services": True,
        }
        taluk_free = {
            "Free Consultation": True,
            "Medicines": True,
            "Diagnostic Tests": True,
            "Hospital Admission": True,
            "Surgery": False,
            "Emergency Services": True,
        }
        phc_free = {
            "Free Consultation": True,
            "Medicines": True,
            "Diagnostic Tests": False,
            "Hospital Admission": False,
            "Surgery": False,
            "Emergency Services": False,
        }

        hospitals_seed = [
            # ==================== HASSAN DISTRICT (8 TALUKS, MIN 2 EACH) ====================
            # 1. Hassan Taluk
            (
                hassan_id,
                "Hassan Institute of Medical Sciences (HIMS) Teaching Hospital",
                "District Hospital",
                "Sri Chamarajendra Hospital Road, Hassan Taluk, Hassan",
                "573201",
                "08172-231699",
                "",
                13.0058,
                76.0992,
                json.dumps(["24x7 Emergency", "ICU / NICU / SNCU", "Maternity & Child Care", "Dialysis", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(district_free),
                "Ayushman Bharat - Arogya Karnataka (AB-ArK), JSSK, KSMSCL Free Drugs",
                "Tertiary teaching hospital in Hassan Taluk.",
                0
            ),
            (
                hassan_id,
                "Primary Health Centre (PHC), Dudda",
                "PHC",
                "Dudda Hobli, Hassan Taluk, Hassan District",
                "573118",
                "Not publicly listed (Verify at facility)",
                "",
                13.0845,
                76.2241,
                json.dumps(["Maternity & Child Care", "Free Pharmacy"]),
                json.dumps(phc_free),
                "NHM, JSSK, KSMSCL Essential Medicines",
                "Government Primary Health Centre serving Dudda in Hassan Taluk.",
                0
            ),
            (
                hassan_id,
                "Community Health Centre (CHC), Mosale Hosahalli",
                "CHC",
                "Mosale Hosahalli, Hassan Taluk, Hassan District",
                "573212",
                "Not publicly listed (Verify at facility)",
                "",
                12.9098,
                76.1432,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Government Community Health Centre in Hassan Taluk.",
                0
            ),

            # 2. Alur Taluk
            (
                hassan_id,
                "Taluk General Hospital, Alur",
                "Taluk Hospital",
                "B.M. Road, Alur Taluk, Hassan District",
                "573213",
                "Not publicly listed (Verify at facility)",
                "",
                12.9765,
                75.9862,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Taluk-level government hospital in Alur Taluk.",
                0
            ),
            (
                hassan_id,
                "Primary Health Centre (PHC), Palya",
                "PHC",
                "Palya Hobli, Alur Taluk, Hassan District",
                "573218",
                "Not publicly listed (Verify at facility)",
                "",
                12.9412,
                75.9154,
                json.dumps(["Maternity & Child Care", "Free Pharmacy"]),
                json.dumps(phc_free),
                "NHM, JSSK, KSMSCL Essential Medicines",
                "Government PHC serving Palya in Alur Taluk.",
                0
            ),

            # 3. Arkalgud Taluk
            (
                hassan_id,
                "Taluk General Hospital, Arkalgud",
                "Taluk Hospital",
                "Hospital Road, Arkalgud Taluk, Hassan District",
                "573102",
                "Not publicly listed (Verify at facility)",
                "",
                12.7689,
                76.0496,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Taluk-level government hospital in Arkalgud Taluk.",
                0
            ),
            (
                hassan_id,
                "Community Health Centre (CHC), Konanur",
                "CHC",
                "Konanur, Arkalgud Taluk, Hassan District",
                "573130",
                "Not publicly listed (Verify at facility)",
                "",
                12.6345,
                76.0381,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Government Community Health Centre in Konanur, Arkalgud Taluk.",
                0
            ),

            # 4. Arsikere Taluk
            (
                hassan_id,
                "Jayachamarajendra Taluk General Hospital, Arsikere",
                "Taluk Hospital",
                "Hospital Road, Arsikere Taluk, Hassan District",
                "573103",
                "Not publicly listed (Verify at facility)",
                "",
                13.3135,
                76.2564,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Taluk-level government hospital in Arsikere Taluk.",
                0
            ),
            (
                hassan_id,
                "Community Health Centre (CHC), Banavara",
                "CHC",
                "Banavara, Arsikere Taluk, Hassan District",
                "573112",
                "Not publicly listed (Verify at facility)",
                "",
                13.4112,
                76.1684,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Government Community Health Centre in Banavara, Arsikere Taluk.",
                0
            ),

            # 5. Belur Taluk
            (
                hassan_id,
                "Taluk General Hospital, Belur",
                "Taluk Hospital",
                "Hospital Road, Belur Taluk, Hassan District",
                "573115",
                "Not publicly listed (Verify at facility)",
                "",
                13.1628,
                75.8659,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Taluk-level government hospital in Belur Taluk.",
                0
            ),
            (
                hassan_id,
                "Community Health Centre (CHC), Halebidu",
                "CHC",
                "Halebidu, Belur Taluk, Hassan District",
                "573121",
                "Not publicly listed (Verify at facility)",
                "",
                13.2131,
                75.9942,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Government Community Health Centre in Halebidu, Belur Taluk.",
                0
            ),

            # 6. Channarayapatna Taluk
            (
                hassan_id,
                "Government General Hospital, Channarayapatna",
                "Taluk Hospital",
                "Byrapura, Channarayapatna Taluk, Hassan District",
                "573116",
                "Not publicly listed (Verify at facility)",
                "",
                12.9036,
                76.3885,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Taluk-level government hospital in Channarayapatna Taluk.",
                0
            ),
            (
                hassan_id,
                "Community Health Centre (CHC), Shravanabelagola",
                "CHC",
                "Shravanabelagola, Channarayapatna Taluk, Hassan District",
                "573135",
                "Not publicly listed (Verify at facility)",
                "",
                12.8576,
                76.4872,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Government Community Health Centre in Shravanabelagola, Channarayapatna Taluk.",
                0
            ),

            # 7. Holenarasipura Taluk
            (
                hassan_id,
                "Government General Hospital, Holenarasipura",
                "Taluk Hospital",
                "State Highway 8, Holenarasipura Taluk, Hassan District",
                "573211",
                "Not publicly listed (Verify at facility)",
                "",
                12.7852,
                76.2454,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Taluk-level government hospital in Holenarasipura Taluk.",
                0
            ),
            (
                hassan_id,
                "Government Mother & Child Hospital, Holenarasipura",
                "Taluk Hospital",
                "Town Centre, Holenarasipura Taluk, Hassan District",
                "573211",
                "Not publicly listed (Verify at facility)",
                "",
                12.7881,
                76.2428,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Government maternal and pediatric hospital in Holenarasipura Taluk.",
                0
            ),

            # 8. Sakaleshpura Taluk
            (
                hassan_id,
                "Crawford Taluk Government Hospital, Sakaleshpura",
                "Taluk Hospital",
                "B.M. Road, Sakaleshpura Taluk, Hassan District",
                "573134",
                "Not publicly listed (Verify at facility)",
                "",
                12.9442,
                75.7634,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Taluk-level government hospital in Sakaleshpura Taluk.",
                0
            ),
            (
                hassan_id,
                "Community Health Centre (CHC), Arehalli",
                "CHC",
                "Arehalli Road, Sakaleshpura Taluk, Hassan District",
                "573101",
                "Not publicly listed (Verify at facility)",
                "",
                13.0715,
                75.8142,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Government Community Health Centre in Arehalli, Sakaleshpura Taluk.",
                0
            ),

            # ==================== RAMANAGARA DISTRICT (5 TALUKS, MIN 2 EACH) ====================
            # 1. Ramanagara Taluk
            (
                ramanagara_id,
                "District Hospital, Ramanagara",
                "District Hospital",
                "B.M. Road, Ijoor, Ramanagara Taluk, Ramanagara",
                "562159",
                "080-27272248",
                "",
                12.7212,
                77.2798,
                json.dumps(["24x7 Emergency", "ICU / NICU / SNCU", "Maternity & Child Care", "Dialysis", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(district_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "District-level government hospital in Ramanagara Taluk.",
                0
            ),
            (
                ramanagara_id,
                "Community Health Centre (CHC), Bidadi",
                "CHC",
                "Bidadi Hobli, Ramanagara Taluk, Ramanagara District",
                "562109",
                "Not publicly listed (Verify at facility)",
                "",
                12.7975,
                77.3852,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Government Community Health Centre in Bidadi, Ramanagara Taluk.",
                0
            ),
            (
                ramanagara_id,
                "Primary Health Centre (PHC), Kootagal",
                "PHC",
                "Kootagal Hobli, Ramanagara Taluk, Ramanagara District",
                "562159",
                "Not publicly listed (Verify at facility)",
                "",
                12.7524,
                77.2118,
                json.dumps(["Maternity & Child Care", "Free Pharmacy"]),
                json.dumps(phc_free),
                "NHM, JSSK, KSMSCL Essential Medicines",
                "Government PHC serving Kootagal in Ramanagara Taluk.",
                0
            ),

            # 2. Channapatna Taluk
            (
                ramanagara_id,
                "Government General Hospital, Channapatna",
                "Taluk Hospital",
                "Railway Station / M.G. Road, Channapatna Taluk, Ramanagara District",
                "562160",
                "080-27251595",
                "",
                12.6518,
                77.2072,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Taluk-level government hospital in Channapatna Taluk.",
                0
            ),
            (
                ramanagara_id,
                "Primary Health Centre (PHC), Akkur",
                "PHC",
                "Iggalur Road, Akkur, Channapatna Taluk, Ramanagara District",
                "562138",
                "Not publicly listed (Verify at facility)",
                "",
                12.5812,
                77.1645,
                json.dumps(["Maternity & Child Care", "Free Pharmacy"]),
                json.dumps(phc_free),
                "NHM, JSSK, KSMSCL Essential Medicines",
                "Government PHC in Akkur, Channapatna Taluk.",
                0
            ),

            # 3. Kanakapura Taluk
            (
                ramanagara_id,
                "Government General Hospital, Kanakapura",
                "Taluk Hospital",
                "Kanakapura Taluk, Ramanagara District",
                "562117",
                "080-27522485",
                "",
                12.5462,
                77.4215,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Taluk-level government hospital in Kanakapura Taluk.",
                0
            ),
            (
                ramanagara_id,
                "Government Maternity Hospital, Kanakapura",
                "Taluk Hospital",
                "Opposite KSRTC Bus Depot, Kanakapura Taluk, Ramanagara District",
                "562117",
                "Not publicly listed (Verify at facility)",
                "",
                12.5495,
                77.4192,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Government maternity facility in Kanakapura Taluk.",
                0
            ),
            (
                ramanagara_id,
                "Primary Health Centre (PHC), Kodihalli",
                "PHC",
                "Near KSRTC Bus Stand, Kodihalli, Kanakapura Taluk, Ramanagara District",
                "562119",
                "Not publicly listed (Verify at facility)",
                "",
                12.4185,
                77.4562,
                json.dumps(["Maternity & Child Care", "Free Pharmacy"]),
                json.dumps(phc_free),
                "NHM, JSSK, KSMSCL Essential Medicines",
                "Government PHC in Kodihalli, Kanakapura Taluk.",
                0
            ),

            # 4. Magadi Taluk
            (
                ramanagara_id,
                "Government Taluk Hospital, Magadi",
                "Taluk Hospital",
                "Magadi Taluk, Ramanagara District",
                "562120",
                "080-27745382",
                "",
                12.9571,
                77.2279,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Taluk-level government hospital in Magadi Taluk.",
                0
            ),
            (
                ramanagara_id,
                "Community Health Centre (CHC), Solur",
                "CHC",
                "NH-75, Solur Hobli, Magadi Taluk, Ramanagara District",
                "562127",
                "Not publicly listed (Verify at facility)",
                "",
                13.0695,
                77.2348,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Government Community Health Centre in Solur, Magadi Taluk.",
                0
            ),

            # 5. Harohalli Taluk
            (
                ramanagara_id,
                "Community Health Centre (CHC), Harohalli",
                "CHC",
                "Kanakapura Road, Harohalli Taluk, Ramanagara District",
                "562112",
                "Not publicly listed (Verify at facility)",
                "",
                12.6952,
                77.4548,
                json.dumps(["24x7 Emergency", "Maternity & Child Care", "Diagnostic Lab / X-Ray", "Free Pharmacy"]),
                json.dumps(taluk_free),
                "AB-ArK, JSSK, KSMSCL Free Drugs",
                "Government Community Health Centre in Harohalli Taluk.",
                0
            ),
            (
                ramanagara_id,
                "Primary Health Centre (PHC), Maralavadi",
                "PHC",
                "Maralavadi Hobli, Harohalli Taluk, Ramanagara District",
                "562121",
                "Not publicly listed (Verify at facility)",
                "",
                12.6015,
                77.5234,
                json.dumps(["Maternity & Child Care", "Free Pharmacy"]),
                json.dumps(phc_free),
                "NHM, JSSK, KSMSCL Essential Medicines",
                "Government PHC serving Maralavadi in Harohalli Taluk.",
                0
            ),
        ]

        cur.executemany("""
            INSERT INTO hospitals (
                district_id, name, category, address, pincode, phone, email,
                latitude, longitude, facilities_json, free_services_json,
                schemes_supported, notes, is_sample_data
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, hospitals_seed)

    if cur.execute("SELECT COUNT(*) AS cnt FROM blood_banks").fetchone()["cnt"] == 0:
        banks_seed = [
            # ==================== HASSAN DISTRICT BLOOD BANKS ====================
            (
                hassan_id,
                "Sri Chamarajendra District Hospital (HIMS) Blood Centre, Hassan",
                "Government",
                "HIMS Campus, Hospital Road, Hassan",
                "08172-231699",
                13.0062,
                76.0996,
                1,
                0
            ),
            (
                hassan_id,
                "Jeeva Raksha Blood Centre, Hassan",
                "Non-Government",
                "1st Floor, Vokkaligara Hostel Building, B.M. Road, Hassan",
                "Not publicly listed (Verify via eRaktKosh)",
                13.0049,
                76.1035,
                1,
                0
            ),
            (
                hassan_id,
                "Jeevasanjeevini Blood Centre, Hassan",
                "Non-Government",
                "2nd Floor, ACR Lab Building, Behind Gandhada Kote, K.R. Puram, Hassan",
                "Not publicly listed (Verify via eRaktKosh)",
                13.0085,
                76.1022,
                1,
                0
            ),
            (
                hassan_id,
                "Manjunath Orthopaedic & Trauma Centre Hospital Blood Centre, Hassan",
                "Non-Government",
                "No. 75, Opp. Vijaya Convent, 4th Cross (Sampige Road Cross), Hassan",
                "Not publicly listed (Verify via eRaktKosh)",
                13.0021,
                76.1068,
                1,
                0
            ),
            (
                hassan_id,
                "Channarayapatna Voluntary Blood Centre",
                "Non-Government",
                "D. Kalenahalli Road, Near KSRTC Bus Stand, Channarayapatna, Hassan District",
                "Not publicly listed (Verify via eRaktKosh)",
                12.9052,
                76.3894,
                1,
                0
            ),

            # ==================== RAMANAGARA DISTRICT BLOOD BANKS ====================
            (
                ramanagara_id,
                "District Hospital Blood Centre, Ramanagara",
                "Government",
                "B.M. Road, Ramanagara",
                "080-27272248",
                12.7215,
                77.2802,
                1,
                0
            ),
            (
                ramanagara_id,
                "Indian Red Cross Society Blood Centre, Ramanagara",
                "Non-Government",
                "1st Floor, District Hospital Premises, Ramanagara",
                "Not publicly listed (Verify via eRaktKosh)",
                12.7218,
                77.2806,
                1,
                0
            ),
            (
                ramanagara_id,
                "Belli Blood Bank, Ramanagara",
                "Non-Government",
                "27-1-1-96A/1, SBM Road, NH-275, Ramanagara",
                "9448702322",
                12.7234,
                77.2825,
                1,
                0
            ),
            (
                ramanagara_id,
                "Dr. Chandramma Dayananda Sagar Institute Blood Centre, Harohalli",
                "Non-Government",
                "2nd Floor, F Block, Harohalli, Kanakapura Road, Ramanagara District",
                "9901749898",
                12.6685,
                77.4412,
                1,
                0
            ),
            (
                ramanagara_id,
                "Jeevamrutha Blood Bank, Channapatna",
                "Non-Government",
                "3rd & 4th Floor, Chaluva Arcade, Parvathi Talkies Road, Channapatna, Ramanagara District",
                "9343863373",
                12.6524,
                77.2061,
                1,
                0
            ),
            (
                ramanagara_id,
                "Sri Chamundeshwari Hospital Blood Centre, Channapatna",
                "Non-Government",
                "Bengaluru–Mysuru NH-275 Highway, Dabanagudde Village, Channapatna Taluk, Ramanagara District",
                "9731658978",
                12.6712,
                77.2245,
                1,
                0
            ),
        ]

        for bank in banks_seed:
            cursor = cur.execute("""
                INSERT INTO blood_banks (
                    district_id, name, ownership, address, phone,
                    latitude, longitude, eraktkosh_listed, is_sample_data
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, bank)
            bank_id = cursor.lastrowid
            for bg in BLOOD_GROUPS:
                cur.execute("""
                    INSERT INTO blood_stock (
                        blood_bank_id, blood_group, units_available,
                        is_verified, verification_source, last_updated
                    ) VALUES (?, ?, NULL, 0, 'Unverified — Call Blood Bank / Check eRaktKosh', NULL)
                """, (bank_id, bg))

    conn.commit()
    conn.close()