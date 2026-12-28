import os
import sqlite3
from flask import Flask, render_template_string, request, redirect

app = Flask(__name__)
DB = os.environ.get("GCASH_DB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gcash.db"))
FIELDS = ["Phone", "Date", "Name", "Transaction_type", "Amount", "Charge", "Wallet", "Cash"]
TYPES = ["Cash-in", "Cash-out", "Load"]

PAGE = """
<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>GCash Records</title>
<style>
body{font-family:system-ui,sans-serif;max-width:1000px;margin:auto;padding:20px}
input,select,button{padding:7px;margin:3px}
.scroll{overflow-x:auto} table{border-collapse:collapse;width:100%}
th,td{border-bottom:1px solid #ddd;padding:8px;text-align:left;white-space:nowrap}
</style>
<h1>GCash Records</h1>
<h2>{{ "Edit record %s" % old.ID if old else "Add record" }}</h2>
<form method="post" action="/save">
  <input type="hidden" name="ID" value="{{ old.ID if old }}">
  <input name="Phone" placeholder="Phone" required value="{{ old.Phone if old }}">
  <input name="Date" type="date" required value="{{ old.Date if old }}">
  <input name="Name" placeholder="Name" required value="{{ old.Name if old }}">
  <select name="Transaction_type">{% for t in types %}
    <option {{ "selected" if old and old.Transaction_type == t }}>{{ t }}</option>{% endfor %}</select>
  {% for f in ["Amount", "Charge", "Wallet", "Cash"] %}
  <input name="{{ f }}" type="number" min="0" placeholder="{{ f }}" required value="{{ old[f] if old }}">
  {% endfor %}
  <button>Save</button> {% if old %}<a href="/">Cancel</a>{% endif %}
</form>
<h2>Summary</h2>
{% for s in summary %}<p>{{ s.Transaction_type }}: {{ s.n }} records, amount {{ s.amount }}, charges {{ s.charge }}</p>{% endfor %}
<h2>Records</h2>
<form>
  <input name="q" placeholder="Name or phone" value="{{ request.args.q }}">
  <select name="type"><option value="">All types</option>{% for t in types %}
    <option {{ "selected" if request.args.type == t }}>{{ t }}</option>{% endfor %}</select>
  <select name="sort">{% for s in ["Date", "Amount"] %}
    <option {{ "selected" if request.args.sort == s }}>{{ s }}</option>{% endfor %}</select>
  <select name="order">{% for o in ["DESC", "ASC"] %}
    <option {{ "selected" if request.args.order == o }}>{{ o }}</option>{% endfor %}</select>
  <button>Apply</button> <a href="/">Clear</a>
</form>
<div class="scroll"><table>
<tr><th>ID</th>{% for f in fields %}<th>{{ f }}</th>{% endfor %}<th></th></tr>
{% for r in rows %}
<tr><td>{{ r.ID }}</td>{% for f in fields %}<td>{{ r[f] }}</td>{% endfor %}
<td><a href="/?edit={{ r.ID }}">Edit</a>
<form method="post" action="/delete/{{ r.ID }}" style="display:inline" onsubmit="return confirm('Delete this record?')"><button>Delete</button></form></td></tr>
{% endfor %}
</table></div>
"""


def query(sql, args=()):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    with con:
        rows = con.execute(sql, args).fetchall()
    con.close()
    return rows


@app.before_request
def block_other_sites():
    origin = request.headers.get("Origin")
    if request.method == "POST" and origin and origin != request.host_url.rstrip("/"):
        return "Blocked", 403


@app.route("/")
def home():
    q = request.args.get("q", "")
    kind = request.args.get("type", "")
    sort = "Amount" if request.args.get("sort") == "Amount" else "Date"
    order = "ASC" if request.args.get("order") == "ASC" else "DESC"
    rows = query(f"""SELECT * FROM Gcash WHERE (Name LIKE ? OR Phone LIKE ?)
        AND (? = '' OR Transaction_type = ?) ORDER BY {sort} {order}""",
        (f"%{q}%", f"%{q}%", kind, kind))
    summary = query("""SELECT Transaction_type, COUNT(*) AS n, SUM(Amount) AS amount,
        SUM(Charge) AS charge FROM Gcash GROUP BY Transaction_type""")
    found = query("SELECT * FROM Gcash WHERE ID = ?", (request.args.get("edit"),))
    return render_template_string(PAGE, rows=rows, summary=summary, types=TYPES,
                                  fields=FIELDS, old=found[0] if found else None)


@app.route("/save", methods=["POST"])
def save():
    values = [request.form[f].strip() for f in FIELDS]
    record_id = request.form.get("ID")
    if record_id:
        sets = ", ".join(f + " = ?" for f in FIELDS)
        query(f"UPDATE Gcash SET {sets} WHERE ID = ?", values + [record_id])
    else:
        query(f"INSERT INTO Gcash({', '.join(FIELDS)}) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", values)
    return redirect("/")


@app.route("/delete/<int:record_id>", methods=["POST"])
def delete(record_id):
    query("DELETE FROM Gcash WHERE ID = ?", (record_id,))
    return redirect("/")