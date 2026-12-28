import json
import os
import secrets
import sqlite3
import time
from datetime import date, datetime, timedelta, timezone
from flask import Flask, abort, render_template, request, redirect, session
from flask.sessions import SecureCookieSessionInterface
from werkzeug.security import check_password_hash

app = Flask(__name__)
DB = os.environ.get("GCASH_DB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gcash.db"))
FIELDS = ["Phone", "Date", "Time", "Name", "Transaction_type", "Amount", "Charge", "Wallet", "Cash"]
TYPES = ["Cash-in", "Cash-out", "Load", "Adjustment"]

def query(sql, args=()):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    with con:
        rows = con.execute(sql, args).fetchall()
    con.close()
    return rows


HERE = os.path.dirname(os.path.abspath(__file__))
SECRET = os.environ.get("GCASH_SECRET", os.path.join(HERE, "secret.json"))
if not os.path.exists(SECRET):
    raise SystemExit("No password yet. Run set_password.py first.")
with open(SECRET) as file:
    settings = json.load(file)


class Cookies(SecureCookieSessionInterface):
    def get_cookie_secure(self, app):
        return request.is_secure  # HTTPS-only cookie when online


app.secret_key = settings["key"]
app.session_interface = Cookies()
app.config.update(SESSION_COOKIE_SAMESITE="Lax", PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
                  MAX_CONTENT_LENGTH=20_000)
failures = []  # times of recent wrong passwords
MANILA = timezone(timedelta(hours=8))  # online servers usually run on UTC


def add_time_column():
    # Adds the column once; existing records are kept
    if "Time" not in [row["name"] for row in query("PRAGMA table_info(Gcash)")]:
        query("ALTER TABLE Gcash ADD COLUMN Time TEXT")


@app.before_request
def guard():
    session.setdefault("token", secrets.token_hex(16))
    if request.method == "POST" and request.form.get("token") != session["token"]:
        abort(400)
    if request.endpoint not in ("login", "static") and not session.get("user"):
        return redirect("/login")


@app.after_request
def headers(response):
    response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    if request.endpoint != "static":
        response.headers["Cache-Control"] = "no-store"
    return response


add_time_column()


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        failures[:] = [t for t in failures if time.time() - t < 300]
        if len(failures) >= 5:
            error = "Too many tries. Wait 5 minutes."
        elif check_password_hash(settings["password"], request.form.get("password", "")):
            session.clear()
            session.permanent = True
            session["user"] = True
            failures.clear()
            return redirect("/")
        else:
            failures.append(time.time())
            error = "Wrong password."
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/login")


def clean(form):
    values = {f: form.get(f, "").strip() for f in FIELDS}
    values["Time"] = values["Time"] or datetime.now(MANILA).strftime("%H:%M")
    if values["Transaction_type"] == "Adjustment":  # money from elsewhere
        values.update(Phone=values["Phone"] or "-", Name=values["Name"] or "Balance adjustment",
                      Amount="0", Charge="0")
    try:
        datetime.strptime(values["Time"], "%H:%M")
        date.fromisoformat(values["Date"])
        if values["Transaction_type"] not in TYPES:
            raise ValueError
        if not 0 < len(values["Name"]) <= 80 or not 0 < len(values["Phone"]) <= 20:
            raise ValueError
        for f in ["Amount", "Charge", "Wallet", "Cash"]:
            values[f] = int(values[f])
            if not 0 <= values[f] <= 1_000_000_000:
                raise ValueError
    except ValueError:
        abort(400, "Check the date, name, phone and numbers, then try again.")
    return [values[f] for f in FIELDS]


@app.route("/")
def home():
    now = datetime.now(MANILA)
    q = request.args.get("q", "")
    kind = request.args.get("type", "")
    sort = "Amount" if request.args.get("sort") == "Amount" else "Date"
    order = "ASC" if request.args.get("order") == "ASC" else "DESC"
    rows = query(f"""SELECT * FROM Gcash WHERE (Name LIKE ? OR Phone LIKE ?)
        AND (? = '' OR Transaction_type = ?) ORDER BY {sort} {order}, Time {order}""",
        (f"%{q}%", f"%{q}%", kind, kind))
    summary = query("""SELECT Transaction_type, COUNT(*) AS n, SUM(Amount) AS amount,
        SUM(Charge) AS charge FROM Gcash GROUP BY Transaction_type""")
    found = query("SELECT * FROM Gcash WHERE ID = ?", (request.args.get("edit"),))
    latest = query("SELECT Wallet, Cash FROM Gcash ORDER BY ID DESC LIMIT 1")
    return render_template("index.html", latest=latest[0] if latest else None, now=now, rows=rows, summary=summary, types=TYPES,
                                  fields=FIELDS, old=found[0] if found else None)


@app.route("/save", methods=["POST"])
def save():
    values = clean(request.form)
    record_id = request.form.get("ID")
    if record_id:
        sets = ", ".join(f + " = ?" for f in FIELDS)
        query(f"UPDATE Gcash SET {sets} WHERE ID = ?", values + [record_id])
    else:
        query(f"INSERT INTO Gcash({', '.join(FIELDS)}) VALUES ({', '.join('?' * len(FIELDS))})", values)
    return redirect("/")


@app.route("/delete/<int:record_id>", methods=["POST"])
def delete(record_id):
    query("DELETE FROM Gcash WHERE ID = ?", (record_id,))
    return redirect("/")
