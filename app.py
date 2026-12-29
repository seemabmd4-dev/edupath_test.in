import os
import json
import re
import shutil
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, jsonify, session
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "edupath_ultra_day_theme_2026")
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
LOCKED_FOLDER = os.path.join(BASE_DIR, "locked_tests")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(LOCKED_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

DB_NAME = os.path.join(BASE_DIR, "database.db")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASS", "change_me_admin")

# Class 10 Maths Standard: 50 PYQ and figure-based MCQs (Answer key strictly for backend checking)
SEED_QUESTIONS = [
    ('The largest number that divides 1251, 9377 and 15628 leaving remainders 1, 2 and 3 respectively is:', '125', '625', '1250', '3125', 'B'),
    ('Two numbers have sum 216 and HCF 18. The number of such unordered pairs is:', '1', '2', '3', '5', 'B'),
    ('If p = a^3*b^2 and q = a*b^3*c, where a, b, c are distinct primes, then LCM(p, q) is:', 'a*b^2', 'a^3*b^2*c', 'a^3*b^3*c', 'a^4*b^5*c', 'C'),
    ('Assertion (A): Two numbers cannot have HCF 18 and LCM 200. Reason (R): The HCF of two numbers always divides their LCM.', 'Both true, R explains A', 'Both true, R does not explain A', 'A true, R false', 'A false, R true', 'A'),
    ('Fig. 1 shows a quadratic p(x) with zeroes alpha and beta. A polynomial with zeroes 2*alpha and 2*beta is:', 'x^2 - 4x - 12', 'x^2 + 4x - 12', 'x^2 - 2x - 12', 'x^2 - 4x - 3', 'A'),
    ('If alpha, beta are zeroes of x^2 - 6x + k and alpha^2 + beta^2 = 20, then k is:', '6', '8', '10', '16', 'B'),
    ('If alpha, beta are zeroes of 2x^2 - 5x + 1, a polynomial with zeroes 1/alpha and 1/beta is:', 'x^2 + 5x + 2', '2x^2 - x + 5', 'x^2 - 2x + 5', 'x^2 - 5x + 2', 'D'),
    ('For what value of k do kx + 3y = k - 3 and 12x + ky = k have infinitely many solutions?', '-6', '0', '6', '+/-6', 'C'),
    ('In Fig. 2, the area (in sq units) of the shaded triangle formed by the two lines and the y-axis is:', '9', '12', '13.5', '27', 'C'),
    ('The digits of a two-digit number add to 9. Nine times the number equals twice the number with reversed digits. The number is:', '18', '27', '72', '81', 'A'),
    ('The equation x^2 + k(2x + k - 1) + 2 = 0 has real and equal roots. Then k is:', '-2', '1', '2', '4', 'C'),
    ('A train covers 360 km at uniform speed. At 5 km/h faster, it takes 1 hour less. Its speed in km/h is:', '36', '40', '45', '50', 'B'),
    ('The value of sqrt(6 + sqrt(6 + sqrt(6 + ...))) is:', '-2', 'sqrt(6)', '3.5', '3', 'D'),
    ('In an AP, m times the mth term equals n times the nth term (m != n). The (m + n)th term is:', '0', 'm + n', 'mn', '1', 'A'),
    ('The sum of the first n terms of an AP is 3n^2 + 5n. Which term is 164?', '26th', '27th', '28th', '29th', 'B'),
    ('The sum of all three-digit numbers that leave remainder 3 when divided by 5 is:', '98550', '98990', '99090', '99990', 'C'),
    ('A(1, 2), B(4, y), C(x, 6), D(3, 5) are vertices of parallelogram ABCD in order. (x, y) is:', '(6, 3)', '(3, 6)', '(5, 2)', '(6, 4)', 'A'),
    ('The y-axis divides the segment joining (5, 6) and (-1, -4) in the ratio:', '1:5', '5:1', '3:2', '2:3', 'B'),
    ('The point on the x-axis equidistant from (2, -5) and (-2, 9) is:', '(7, 0)', '(-5, 0)', '(0, -7)', '(-7, 0)', 'D'),
    ('A circle has centre (2, 1). One end of a diameter is (-1, 5). The other end and the diameter length are:', '(5, -3), 5', '(3, 5), 10', '(5, -3), 10', '(-4, 9), 10', 'C'),
    ('In Fig. 3, DE || BC. The value of x is:', '3', '4', '5', '6', 'B'),
    ('In trapezium ABCD (Fig. 4), AO = 3x - 19, OC = x - 5, BO = x - 3 and OD = 3. The value(s) of x are:', '8 only', '9 only', '8 or 9', '7 or 10', 'C'),
    ('In Fig. 5, BD = 4 cm and DC = 9 cm. AD equals:', '5 cm', '6 cm', '6.5 cm', '36 cm', 'B'),
    ('A girl 90 cm tall walks away from a 3.6 m lamp post at 1.2 m/s. The length of her shadow after 4 seconds is:', '1.2 m', '1.6 m', '2 m', '2.4 m', 'B'),
    ('Triangle ABC ~ Triangle PQR. Their perimeters are 36 cm and 24 cm. If PQ = 10 cm, then AB is:', '12 cm', '20/3 cm', '18 cm', '15 cm', 'D'),
    ('In Fig. 6, PQ is a chord of length 8 cm in a circle of radius 5 cm. Tangents at P and Q meet at T. TP is:', '20/3 cm', '15/4 cm', '6 cm', '25/3 cm', 'A'),
    ('In Fig. 7, the incircle of radius 4 cm touches BC at D, with BD = 8 cm and DC = 6 cm. AB is:', '13 cm', '14 cm', '15 cm', '16 cm', 'C'),
    ('A quadrilateral ABCD circumscribes a circle. If AB = 6, BC = 7 and CD = 4 cm, then AD is:', '3 cm', '4 cm', '5 cm', '9 cm', 'A'),
    ('Two concentric circles have radii 5 cm and 3 cm. A chord of the larger circle touching the smaller has length:', '4 cm', '6 cm', '8 cm', '10 cm', 'C'),
    ('If sin(theta) + cos(theta) = sqrt(2) (theta acute), then tan(theta) + cot(theta) is:', '1', '2', 'sqrt(2)', '4', 'B'),
    ('If sec(theta) + tan(theta) = p, then sin(theta) equals:', '(p^2+1)/(p^2-1)', '2p/(p^2+1)', '(p^2-1)/(p^2+1)', 'sin A', 'C'),
    ('If sin A + sin^2 A = 1, then cos^2 A + cos^4 A is:', '0', '1', '2', 'sin A', 'B'),
    ('(1 + tan(theta) + sec(theta))(1 + cot(theta) - cosec(theta)) equals:', '0', '1', '2', '-1', 'C'),
    ('If tan(A + B) = sqrt(3) and tan(A - B) = 1/sqrt(3), where A > B and A + B is acute, then A and B are:', '45 deg, 15 deg', '60 deg, 30 deg', '30 deg, 15 deg', '40 deg, 20 deg', 'A'),
    ('In Fig. 8, PQ = 20 m. The height of tower BT is:', '10 m', '10*sqrt(3) m', '20*sqrt(3) m', '30 m', 'B'),
    ('In Fig. 9, from the top of a 7 m building, the elevation of the tower top is 60 deg and depression of its foot is 45 deg. The tower height is:', '7*sqrt(3) m', '14 m', '7*(sqrt(3)-1) m', '7*(sqrt(3)+1) m', 'D'),
    ('The angles of elevation of a tower top from two points 4 m and 9 m from its base, in the same line, are complementary. The height is:', '5 m', '6 m', '6.5 m', '36 m', 'B'),
    ('In Fig. 10, angle AOB = 90 deg. The area of the shaded minor segment is:', '42 cm^2', '56 cm^2', '98 cm^2', '154 cm^2', 'B'),
    ('The minute hand of a clock is 14 cm long. The area it sweeps in 5 minutes is:', '154/3 cm^2', '154/5 cm^2', '77/3 cm^2', '308/3 cm^2', 'A'),
    ('The area of the shaded segment in Fig. 11 is:', '(462 - 441*sqrt(3)/2) cm^2', '(231 - 441*sqrt(3)/4) cm^2', '(462 - 441*sqrt(3)/4) cm^2', '(462 + 441*sqrt(3)/4) cm^2', 'C'),
    ('The toy in Fig. 12 is a cone on a hemisphere of the same radius. Its total surface area is:', '137.5 cm^2', '214.5 cm^2', '253 cm^2', '291.5 cm^2', 'B'),
    ('In Fig. 13, a hemisphere is scooped out from each end of a solid cylinder. The total surface area of the article is:', '297 cm^2', '335.5 cm^2', '374 cm^2', '451 cm^2', 'C'),
    ('A cube of side 7 cm is surmounted by a hemisphere of diameter 7 cm. The total surface area of the solid is:', '294 cm^2', '332.5 cm^2', '371 cm^2', '448 cm^2', 'B'),
    ('The mode of the data in Fig. 14 is:', '25', '26', '27', '28', 'C'),
    ('The median of the data in Fig. 14 (shown with Q44) is nearest to:', '24.67', '25', '26.67', '28.33', 'C'),
    ('Classes 0-20, 20-40 and 40-60 have frequencies 5, f and 3. If the mean is 28, then f is:', '8', '10', '11', '12', 'D'),
    ('Two dice are thrown. The probability that the product of the numbers is a perfect square is:', '1/6', '2/9', '7/36', '1/4', 'B'),
    ('All red face cards are removed from a deck of 52 cards. One card is drawn from the rest. The probability that it is a face card is:', '3/13', '3/26', '3/23', '6/23', 'C'),
    ('The probability that a leap year, selected at random, has 53 Sundays is:', '1/7', '2/7', '53/366', '3/7', 'B'),
    ('The spinner in Fig. 15 is spun once. The probability of getting a prime number or a multiple of 4 is:', '1/2', '5/8', '7/8', '3/4', 'D'),
]

def get_db():
    conn = sqlite3.connect(DB_NAME, timeout=15, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def safe_folder_name(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip().lower()).strip("_")
    return cleaned or "student"

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            logo_url TEXT DEFAULT '',
            pdf_url TEXT DEFAULT '',
            scoreboard_public INTEGER DEFAULT 0,
            timer_minutes INTEGER DEFAULT 60,
            test_title TEXT DEFAULT 'Class 10 Maths: 50 PYQ & Figure MCQs'
        )
    """)
    c.execute("INSERT OR IGNORE INTO settings (id) VALUES (1)")
    try:
        c.execute("ALTER TABLE settings ADD COLUMN pdf_url TEXT DEFAULT ''")
    except Exception:
        pass
    c.execute("""
        UPDATE settings
        SET test_title = 'Class 10 Maths: 50 PYQ & Figure MCQs',
            timer_minutes = 60
        WHERE id = 1 AND test_title = 'Class 10 Math - Board Special MCQ Test'
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            opt_a TEXT NOT NULL,
            opt_b TEXT NOT NULL,
            opt_c TEXT NOT NULL,
            opt_d TEXT NOT NULL,
            correct_opt TEXT NOT NULL
        )
    """)

    existing_count = c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    first_q = c.execute("SELECT question FROM questions ORDER BY id ASC LIMIT 1").fetchone()
    if existing_count != 50 or not first_q or "1251, 9377 and 15628" not in first_q["question"]:
        c.execute("DELETE FROM questions")
        c.executemany("""
            INSERT INTO questions (question, opt_a, opt_b, opt_c, opt_d, correct_opt)
            VALUES (?, ?, ?, ?, ?, ?)
        """, SEED_QUESTIONS)

    c.execute("""
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT UNIQUE,
            folder_name TEXT,
            score INTEGER DEFAULT 0,
            wrong INTEGER DEFAULT 0,
            skipped INTEGER DEFAULT 0,
            total_marks INTEGER DEFAULT 0,
            answers_json TEXT DEFAULT '{}',
            rating INTEGER DEFAULT 0,
            feedback TEXT DEFAULT '',
            submitted_at TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

def get_settings():
    conn = get_db()
    try:
        row = conn.execute("SELECT * FROM settings WHERE id = 1").fetchone()
        return dict(row) if row else {
            "logo_url": "",
            "scoreboard_public": 0,
            "timer_minutes": 60,
            "test_title": "Class 10 Maths: 50 PYQ & Figure MCQs"
        }
    finally:
        conn.close()

def build_review_payload(answers: dict):
    conn = get_db()
    try:
        q_rows = conn.execute("SELECT * FROM questions ORDER BY id ASC").fetchall()
    finally:
        conn.close()

    review = []
    correct_count = 0
    wrong_count = 0
    skipped_count = 0

    for q in q_rows:
        qid = str(q["id"])
        selected = answers.get(qid, "") or answers.get(q["id"], "")
        correct = q["correct_opt"]
        if not selected:
            status = "skipped"
            skipped_count += 1
        elif selected == correct:
            status = "correct"
            correct_count += 1
        else:
            status = "wrong"
            wrong_count += 1

        review.append({
            "id": q["id"],
            "question": q["question"],
            "opt_a": q["opt_a"],
            "opt_b": q["opt_b"],
            "opt_c": q["opt_c"],
            "opt_d": q["opt_d"],
            "correct_opt": correct,
            "selected_opt": selected,
            "status": status
        })

    return review, correct_count, wrong_count, skipped_count, len(q_rows)

@app.route("/")
def home():
    return render_template("index.html")


def _find_question_paper_pdf():
    s = get_settings()
    custom_pdf = (s.get("pdf_url") or "").strip()
    if custom_pdf:
        rel = custom_pdf.lstrip("/")
        cand = os.path.join(BASE_DIR, rel)
        if os.path.isfile(cand):
            return cand
    preferred = (
        "Class 10 Maths 50 Hard MCQ_4.pdf",
        "Class 10 Maths 50 Hard MCQ_3.pdf",
        "Class 10 Maths 50 Hard MCQ_2.pdf",
        "Class 10 Maths 50 Hard MCQ.pdf",
        "Class 10 Maths Standard 50 PYQ and figure-based MCQs.pdf",
        "Edupath_Class_10_Maths_50_MCQ_Syed_Muhammad_Imran.pdf",
    )
    roots = (
        BASE_DIR,
        os.path.join(BASE_DIR, "static"),
        os.path.join(BASE_DIR, "static", "uploads"),
        os.path.join(BASE_DIR, "uploads"),
        os.path.join(BASE_DIR, "templates"),
    )
    for root in roots:
        if not os.path.isdir(root):
            continue
        for name in preferred:
            p = os.path.join(root, name)
            if os.path.isfile(p):
                return p
        for fname in sorted(os.listdir(root)):
            low = fname.lower()
            if low.endswith(".pdf") and ("mcq" in low or "math" in low or "question" in low or "edupath" in low):
                return os.path.join(root, fname)
        for fname in sorted(os.listdir(root)):
            if fname.lower().endswith(".pdf"):
                return os.path.join(root, fname)
    return None

@app.route("/api/answer-key-pdf", methods=["GET"])
def answer_key_pdf():
    from flask import send_file
    p = _find_question_paper_pdf()
    if p:
        return send_file(p, mimetype="application/pdf", as_attachment=False)
    return jsonify({"ok": False, "msg": "PDF file not found in project folder."}), 404

@app.route("/api/download-question-paper", methods=["GET"])
def download_question_paper():
    from flask import send_file
    p = _find_question_paper_pdf()
    if p:
        return send_file(
            p,
            mimetype="application/pdf",
            as_attachment=True,
            download_name="Edupath_Class_10_Maths_50_MCQ_Syed_Muhammad_Imran.pdf"
        )
    return jsonify({"ok": False, "msg": "Question paper PDF not found in project folder."}), 404

@app.route("/api/state", methods=["GET"])
def api_state():
    try:
        settings = get_settings()
        is_admin = bool(session.get("is_admin", False))
        conn = get_db()
        try:
            if is_admin:
                q_rows = conn.execute("SELECT * FROM questions ORDER BY id ASC").fetchall()
            else:
                q_rows = conn.execute(
                    "SELECT id, question, opt_a, opt_b, opt_c, opt_d FROM questions ORDER BY id ASC"
                ).fetchall()
            questions = [dict(r) for r in q_rows]

            scores = []
            if is_admin or settings.get("scoreboard_public") == 1:
                cols = (
                    "student_name, folder_name, score, wrong, skipped, total_marks, rating, feedback, submitted_at"
                    if is_admin
                    else "student_name, score, total_marks, submitted_at"
                )
                s_rows = conn.execute(f"SELECT {cols} FROM attempts ORDER BY score DESC, id ASC").fetchall()
                scores = [dict(r) for r in s_rows]
        finally:
            conn.close()

        return jsonify({
            "ok": True,
            "settings": settings,
            "is_admin": is_admin,
            "questions": questions,
            "scores": scores,
            "pdf_available": bool(_find_question_paper_pdf())
        })
    except Exception as e:
        return jsonify({"ok": False, "msg": str(e), "settings": get_settings(), "is_admin": False, "questions": [], "scores": []}), 500

@app.route("/api/start-test", methods=["POST"])
def start_test():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"ok": False, "msg": "Kripya apna poora naam likhein!"}), 400

    conn = get_db()
    try:
        existing = conn.execute(
            "SELECT * FROM attempts WHERE LOWER(TRIM(student_name)) = LOWER(TRIM(?))", (name,)
        ).fetchone()
    finally:
        conn.close()

    if existing:
        try:
            answers = json.loads(existing["answers_json"] or "{}")
        except Exception:
            answers = {}
        review, _, _, _, _ = build_review_payload(answers)
        return jsonify({
            "ok": True,
            "locked": True,
            "student_name": existing["student_name"],
            "score": existing["score"],
            "wrong": existing["wrong"],
            "skipped": existing["skipped"],
            "total": existing["total_marks"],
            "submitted_at": existing["submitted_at"],
            "has_rated": (existing["rating"] or 0) > 0,
            "review": review
        })

    return jsonify({"ok": True, "locked": False, "name": name})

@app.route("/api/submit-test", methods=["POST"])
def submit_test():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    answers = data.get("answers") or {}

    if not name:
        return jsonify({"ok": False, "msg": "Student name missing hai!"}), 400

    clean_answers = {str(k): str(v) for k, v in answers.items() if v}

    review, score, wrong, skipped, total = build_review_payload(clean_answers)
    now = datetime.now().strftime("%d %b %Y, %I:%M %p")
    folder_name = safe_folder_name(name)

    conn = get_db()
    try:
        dup = conn.execute(
            "SELECT id FROM attempts WHERE LOWER(TRIM(student_name)) = LOWER(TRIM(?))", (name,)
        ).fetchone()
        if dup:
            return jsonify({"ok": False, "msg": "Ye naam pehle se registered hai aur test lock ho chuka hai!"}), 403
        conn.execute("""
            INSERT INTO attempts (student_name, folder_name, score, wrong, skipped, total_marks, answers_json, submitted_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, folder_name, score, wrong, skipped, total, json.dumps(clean_answers), now))
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({"ok": False, "msg": "Aapka test pehle hi submit aur lock ho chuka hai!"}), 403
    except Exception as e:
        return jsonify({"ok": False, "msg": f"Server error: {str(e)}"}), 500
    finally:
        conn.close()

    try:
        student_dir = os.path.join(LOCKED_FOLDER, folder_name)
        os.makedirs(student_dir, exist_ok=True)
        with open(os.path.join(student_dir, "attempt.json"), "w", encoding="utf-8") as f:
            json.dump({
                "student_name": name,
                "folder": folder_name,
                "score": score,
                "wrong": wrong,
                "skipped": skipped,
                "total": total,
                "submitted_at": now,
                "answers": clean_answers
            }, f, indent=2)
    except Exception:
        pass

    return jsonify({
        "ok": True,
        "student_name": name,
        "score": score,
        "wrong": wrong,
        "skipped": skipped,
        "total": total,
        "submitted_at": now,
        "has_rated": False,
        "review": review
    })

@app.route("/api/rate-website", methods=["POST"])
def rate_website():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    try:
        rating = int(data.get("rating", 0))
    except (ValueError, TypeError):
        rating = 0
    feedback = (data.get("feedback") or "").strip()

    if not name or rating < 1 or rating > 5:
        return jsonify({"ok": False, "msg": "Kripya 1 se 5 star select karein."}), 400

    conn = get_db()
    try:
        conn.execute(
            "UPDATE attempts SET rating=?, feedback=? WHERE LOWER(student_name)=LOWER(?)",
            (rating, feedback, name)
        )
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True, "msg": "Shukriya! Aapki rating EDUPATH ko bhej diya gaya hai."})

# --- ADMIN ROUTES ---
@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    data = request.get_json(silent=True) or {}
    pwd = (data.get("password") or "").strip()
    if pwd == ADMIN_PASSWORD:
        session["is_admin"] = True
        return jsonify({"ok": True})
    return jsonify({"ok": False, "msg": "Galat password! ADMIN_PASS env set karein."}), 401

@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():
    session.pop("is_admin", None)
    return jsonify({"ok": True})

@app.route("/api/admin/upload-pdf", methods=["POST"])
def admin_upload_pdf():
    if not session.get("is_admin"):
        return jsonify({"ok": False, "msg": "Admin login required"}), 403
    if "pdf" not in request.files:
        return jsonify({"ok": False, "msg": "PDF file select karein."}), 400
    file = request.files["pdf"]
    if not file or not file.filename:
        return jsonify({"ok": False, "msg": "PDF file select karein."}), 400
    filename = secure_filename(file.filename)
    if not filename.lower().endswith(".pdf"):
        return jsonify({"ok": False, "msg": "Sirf .pdf file allow hai."}), 400
    saved_name = f"edupath_paper_{int(datetime.now().timestamp())}.pdf"
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], saved_name)
    file.save(save_path)
    pdf_url = f"/static/uploads/{saved_name}"
    conn = get_db()
    try:
        conn.execute("UPDATE settings SET pdf_url=? WHERE id=1", (pdf_url,))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True, "pdf_url": pdf_url, "filename": filename})

@app.route("/api/admin/settings", methods=["POST"])
def update_settings():
    if not session.get("is_admin"):
        return jsonify({"ok": False, "msg": "Admin login required"}), 403

    test_title = (request.form.get("test_title") or "Class 10 Maths: 50 PYQ & Figure MCQs").strip()
    try:
        timer_minutes = max(1, int(request.form.get("timer_minutes", 60)))
    except (ValueError, TypeError):
        timer_minutes = 60
    scoreboard_public = 1 if request.form.get("scoreboard_public") == "true" else 0

    conn = get_db()
    try:
        current_row = conn.execute("SELECT logo_url FROM settings WHERE id=1").fetchone()
        logo_url = current_row["logo_url"] if current_row else ""

        if "logo" in request.files:
            file = request.files["logo"]
            if file and file.filename:
                filename = secure_filename(file.filename)
                ext = os.path.splitext(filename)[1].lower() or ".png"
                saved_name = f"edupath_logo_{int(datetime.now().timestamp())}{ext}"
                save_path = os.path.join(app.config["UPLOAD_FOLDER"], saved_name)
                file.save(save_path)
                logo_url = f"/static/uploads/{saved_name}"

        conn.execute("""
            UPDATE settings SET logo_url=?, scoreboard_public=?, timer_minutes=?, test_title=? WHERE id=1
        """, (logo_url, scoreboard_public, timer_minutes, test_title))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True, "logo_url": logo_url})

@app.route("/api/admin/add-question", methods=["POST"])
def add_question():
    if not session.get("is_admin"):
        return jsonify({"ok": False, "msg": "Admin login required"}), 403
    d = request.get_json(silent=True) or {}
    if not all([d.get("question"), d.get("opt_a"), d.get("opt_b"), d.get("opt_c"), d.get("opt_d"), d.get("correct_opt")]):
        return jsonify({"ok": False, "msg": "Saare fields bharna zaroori hai."}), 400
    conn = get_db()
    try:
        conn.execute("""
            INSERT INTO questions (question, opt_a, opt_b, opt_c, opt_d, correct_opt)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (d["question"], d["opt_a"], d["opt_b"], d["opt_c"], d["opt_d"], d["correct_opt"]))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True})

@app.route("/api/admin/delete-question/<int:qid>", methods=["DELETE"])
def delete_question(qid):
    if not session.get("is_admin"):
        return jsonify({"ok": False, "msg": "Admin login required"}), 403
    conn = get_db()
    try:
        conn.execute("DELETE FROM questions WHERE id=?", (qid,))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True})


@app.route("/api/admin/reload-pdf-questions", methods=["POST"])
def reload_pdf_questions():
    if not session.get("is_admin"):
        return jsonify({"ok": False, "msg": "Admin login required"}), 403
    conn = get_db()
    try:
        conn.execute("DELETE FROM questions")
        conn.executemany("""
            INSERT INTO questions (question, opt_a, opt_b, opt_c, opt_d, correct_opt)
            VALUES (?, ?, ?, ?, ?, ?)
        """, SEED_QUESTIONS)
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True, "count": len(SEED_QUESTIONS)})

@app.route("/api/admin/reset-student", methods=["POST"])
def reset_student():
    if not session.get("is_admin"):
        return jsonify({"ok": False, "msg": "Admin login required"}), 403
    d = request.get_json(silent=True) or {}
    name = (d.get("name") or "").strip()
    conn = get_db()
    try:
        row = conn.execute("SELECT folder_name FROM attempts WHERE student_name=?", (name,)).fetchone()
        conn.execute("DELETE FROM attempts WHERE student_name=?", (name,))
        conn.commit()
    finally:
        conn.close()

    if row and row["folder_name"]:
        student_dir = os.path.join(LOCKED_FOLDER, row["folder_name"])
        if os.path.exists(student_dir):
            shutil.rmtree(student_dir, ignore_errors=True)

    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=5000)