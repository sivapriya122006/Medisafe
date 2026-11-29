from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import sqlite3, json, os
from datetime import datetime, date
from fuzzy_engine import check_interaction
from database import init_db, get_db

app = Flask(__name__)
app.secret_key = "medisafe_secret_2024"

# ── Init DB on startup ──────────────────────────────────────────────────────
with app.app_context():
    init_db()

# ── Helpers ─────────────────────────────────────────────────────────────────
def current_user():
    return session.get("user_id")

TRANSLATIONS = {
    "en": {
        "dashboard": "Dashboard", "profile": "Profile",
        "medicines": "My Medicines", "checker": "Drug Checker",
        "add_medicine": "Add Medicine", "name": "Medicine Name",
        "dosage": "Dosage", "frequency": "Frequency",
        "time_morning": "Morning", "time_afternoon": "Afternoon",
        "time_night": "Night", "taken": "Mark Taken",
        "missed": "Missed", "interaction_title": "Drug Interaction Checker",
        "check_btn": "Check Interaction", "safe": "SAFE",
        "mild": "MILD RISK", "dangerous": "DANGEROUS",
        "welcome": "Welcome back", "todays_meds": "Today's Medicines",
        "total_meds": "Total Medicines", "taken_today": "Taken Today",
        "missed_today": "Missed Today", "reminder_set": "Reminder Set",
    },
    "ta": {
        "dashboard": "முகப்பு", "profile": "சுயவிவரம்",
        "medicines": "என் மருந்துகள்", "checker": "மருந்து சரிபார்ப்பு",
        "add_medicine": "மருந்து சேர்க்கவும்", "name": "மருந்தின் பெயர்",
        "dosage": "அளவு", "frequency": "எத்தனை முறை",
        "time_morning": "காலை", "time_afternoon": "மதியம்",
        "time_night": "இரவு", "taken": "எடுத்தாகிவிட்டது",
        "missed": "தவறவிட்டது", "interaction_title": "மருந்து தொடர்பு சரிபார்ப்பு",
        "check_btn": "சரிபார்க்கவும்", "safe": "பாதுகாப்பானது",
        "mild": "லேசான ஆபத்து", "dangerous": "மிகவும் ஆபத்தானது",
        "welcome": "வரவேற்கிறோம்", "todays_meds": "இன்றைய மருந்துகள்",
        "total_meds": "மொத்த மருந்துகள்", "taken_today": "இன்று எடுத்தவை",
        "missed_today": "தவறியவை", "reminder_set": "நினைவூட்டல் அமைக்கப்பட்டது",
    }
}

def t(key):
    lang = session.get("lang", "en")
    return TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, key)

# ── Auth Routes ──────────────────────────────────────────────────────────────
@app.route("/")
def index():
    if current_user():
        return redirect(url_for("dashboard"))
    return render_template("login.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        data = request.get_json()
        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (name, email, password, age, role, lang) VALUES (?,?,?,?,?,?)",
                (data["name"], data["email"], data["password"], data.get("age",60), data.get("role","patient"), data.get("lang","en"))
            )
            db.commit()
            return jsonify({"success": True})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)})
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (data["email"], data["password"])
    ).fetchone()
    if user:
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["lang"] = user["lang"]
        session["role"] = user["role"]
        return jsonify({"success": True})
    return jsonify({"success": False, "error": "Invalid credentials"})

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/set_lang/<lang>")
def set_lang(lang):
    session["lang"] = lang if lang in ["en","ta"] else "en"
    db = get_db()
    if current_user():
        db.execute("UPDATE users SET lang=? WHERE id=?", (session["lang"], current_user()))
        db.commit()
    return redirect(request.referrer or url_for("dashboard"))

# ── Dashboard ────────────────────────────────────────────────────────────────
@app.route("/dashboard")
def dashboard():
    if not current_user():
        return redirect(url_for("index"))
    db = get_db()
    today = date.today().isoformat()
    medicines = db.execute(
        "SELECT * FROM medicines WHERE user_id=? AND active=1 ORDER BY time_slot", 
        (current_user(),)
    ).fetchall()
    logs = db.execute(
        "SELECT medicine_id, status FROM medicine_logs WHERE user_id=? AND log_date=?",
        (current_user(), today)
    ).fetchall()
    log_map = {l["medicine_id"]: l["status"] for l in logs}
    taken = sum(1 for l in logs if l["status"] == "taken")
    missed = sum(1 for l in logs if l["status"] == "missed")
    recent_interactions = db.execute(
        "SELECT * FROM interaction_logs WHERE user_id=? ORDER BY checked_at DESC LIMIT 5",
        (current_user(),)
    ).fetchall()
    return render_template("dashboard.html",
        medicines=medicines, log_map=log_map,
        taken=taken, missed=missed,
        total=len(medicines),
        recent_interactions=recent_interactions,
        translations=TRANSLATIONS[session.get("lang","en")],
        t=t, lang=session.get("lang","en"),
        username=session.get("user_name","")
    )

# ── Medicines ────────────────────────────────────────────────────────────────
@app.route("/medicines")
def medicines():
    if not current_user():
        return redirect(url_for("index"))
    db = get_db()
    meds = db.execute(
        "SELECT * FROM medicines WHERE user_id=? ORDER BY time_slot",
        (current_user(),)
    ).fetchall()
    return render_template("medicines.html",
        medicines=meds, t=t,
        lang=session.get("lang","en"),
        translations=TRANSLATIONS[session.get("lang","en")]
    )

@app.route("/api/medicines", methods=["GET"])
def api_get_medicines():
    if not current_user():
        return jsonify([])
    db = get_db()
    meds = db.execute(
        "SELECT * FROM medicines WHERE user_id=? AND active=1",
        (current_user(),)
    ).fetchall()
    return jsonify([dict(m) for m in meds])

@app.route("/api/medicines/add", methods=["POST"])
def add_medicine():
    if not current_user():
        return jsonify({"success": False})
    data = request.get_json()
    db = get_db()
    db.execute(
        """INSERT INTO medicines (user_id, name, dosage, frequency, time_slot, 
           start_date, end_date, notes, severity_score, active)
           VALUES (?,?,?,?,?,?,?,?,?,1)""",
        (current_user(), data["name"], data["dosage"], data["frequency"],
         data["time_slot"], data.get("start_date", date.today().isoformat()),
         data.get("end_date",""), data.get("notes",""),
         data.get("severity_score", 5))
    )
    db.commit()
    return jsonify({"success": True})

@app.route("/api/medicines/delete/<int:med_id>", methods=["POST"])
def delete_medicine(med_id):
    if not current_user():
        return jsonify({"success": False})
    db = get_db()
    db.execute("UPDATE medicines SET active=0 WHERE id=? AND user_id=?", (med_id, current_user()))
    db.commit()
    return jsonify({"success": True})

@app.route("/api/medicines/log", methods=["POST"])
def log_medicine():
    if not current_user():
        return jsonify({"success": False})
    data = request.get_json()
    db = get_db()
    today = date.today().isoformat()
    existing = db.execute(
        "SELECT id FROM medicine_logs WHERE user_id=? AND medicine_id=? AND log_date=?",
        (current_user(), data["medicine_id"], today)
    ).fetchone()
    if existing:
        db.execute(
            "UPDATE medicine_logs SET status=? WHERE id=?",
            (data["status"], existing["id"])
        )
    else:
        db.execute(
            "INSERT INTO medicine_logs (user_id, medicine_id, log_date, status) VALUES (?,?,?,?)",
            (current_user(), data["medicine_id"], today, data["status"])
        )
    db.commit()
    return jsonify({"success": True})

# ── Drug Interaction Checker ─────────────────────────────────────────────────
@app.route("/checker")
def checker():
    if not current_user():
        return redirect(url_for("index"))
    db = get_db()
    meds = db.execute(
        "SELECT * FROM medicines WHERE user_id=? AND active=1",
        (current_user(),)
    ).fetchall()
    history = db.execute(
        "SELECT * FROM interaction_logs WHERE user_id=? ORDER BY checked_at DESC LIMIT 10",
        (current_user(),)
    ).fetchall()
    return render_template("checker.html",
        medicines=meds, history=history,
        t=t, lang=session.get("lang","en"),
        translations=TRANSLATIONS[session.get("lang","en")]
    )

@app.route("/api/check_interaction", methods=["POST"])
def api_check_interaction():
    if not current_user():
        return jsonify({"success": False})
    data = request.get_json()
    db = get_db()
    med1 = db.execute("SELECT * FROM medicines WHERE id=? AND user_id=?",
        (data["med1_id"], current_user())).fetchone()
    med2 = db.execute("SELECT * FROM medicines WHERE id=? AND user_id=?",
        (data["med2_id"], current_user())).fetchone()
    if not med1 or not med2:
        return jsonify({"success": False, "error": "Medicine not found"})
    result = check_interaction(med1["severity_score"], med2["severity_score"])
    lang = session.get("lang", "en")
    explanations = {
        "safe": {
            "en": f"{med1['name']} and {med2['name']} can be taken together safely. No significant interaction detected.",
            "ta": f"{med1['name']} மற்றும் {med2['name']} ஒன்றாக எடுக்கலாம். எந்த ஆபத்தும் இல்லை."
        },
        "mild": {
            "en": f"{med1['name']} and {med2['name']} may have a mild interaction. Monitor for side effects and consult your doctor.",
            "ta": f"{med1['name']} மற்றும் {med2['name']} லேசான தொடர்பு உள்ளது. மருத்துவரிடம் ஆலோசிக்கவும்."
        },
        "dangerous": {
            "en": f"WARNING: {med1['name']} and {med2['name']} have a dangerous interaction. Do NOT take together without doctor supervision.",
            "ta": f"எச்சரிக்கை: {med1['name']} மற்றும் {med2['name']} மிகவும் ஆபத்தான தொடர்பு உள்ளது. மருத்துவரை உடனே அணுகவும்."
        }
    }
    explanation = explanations[result["level"]][lang]
    db.execute(
        """INSERT INTO interaction_logs 
           (user_id, med1_name, med2_name, result, score, explanation, checked_at)
           VALUES (?,?,?,?,?,?,?)""",
        (current_user(), med1["name"], med2["name"], result["level"],
         result["score"], explanation, datetime.now().isoformat())
    )
    db.commit()
    return jsonify({
        "success": True,
        "level": result["level"],
        "score": round(result["score"], 2),
        "explanation": explanation,
        "med1": med1["name"],
        "med2": med2["name"]
    })

# ── Profile ──────────────────────────────────────────────────────────────────
@app.route("/profile")
def profile():
    if not current_user():
        return redirect(url_for("index"))
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id=?", (current_user(),)).fetchone()
    stats = {
        "total_medicines": db.execute(
            "SELECT COUNT(*) as c FROM medicines WHERE user_id=? AND active=1", (current_user(),)
        ).fetchone()["c"],
        "total_taken": db.execute(
            "SELECT COUNT(*) as c FROM medicine_logs WHERE user_id=? AND status='taken'", (current_user(),)
        ).fetchone()["c"],
        "total_checks": db.execute(
            "SELECT COUNT(*) as c FROM interaction_logs WHERE user_id=?", (current_user(),)
        ).fetchone()["c"],
    }
    return render_template("profile.html",
        user=dict(user), stats=stats,
        t=t, lang=session.get("lang","en"),
        translations=TRANSLATIONS[session.get("lang","en")]
    )

@app.route("/api/profile/update", methods=["POST"])
def update_profile():
    if not current_user():
        return jsonify({"success": False})
    data = request.get_json()
    db = get_db()
    db.execute("UPDATE users SET name=?, age=? WHERE id=?",
        (data["name"], data["age"], current_user()))
    db.commit()
    session["user_name"] = data["name"]
    return jsonify({"success": True})

# ── Reminders API ────────────────────────────────────────────────────────────
@app.route("/api/reminders")
def get_reminders():
    if not current_user():
        return jsonify([])
    db = get_db()
    today = date.today().isoformat()
    meds = db.execute(
        "SELECT * FROM medicines WHERE user_id=? AND active=1",
        (current_user(),)
    ).fetchall()
    logs = db.execute(
        "SELECT medicine_id FROM medicine_logs WHERE user_id=? AND log_date=? AND status='taken'",
        (current_user(), today)
    ).fetchall()
    taken_ids = {l["medicine_id"] for l in logs}
    pending = [dict(m) for m in meds if m["id"] not in taken_ids]
    return jsonify(pending)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
