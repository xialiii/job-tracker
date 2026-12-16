import sqlite3
import csv
import io
from flask import Flask, render_template, request, redirect, url_for, Response
from datetime import date, datetime, timedelta

app = Flask(__name__)
STATUSES = ["Applied", "Interviewing", "Offer", "Rejected"]

@app.template_filter("friendly_date")
def friendly_date(value):
    if not value:
        return ""
    try:
        d = datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return value
    text = d.strftime("%b ") + str(d.day)
    if d.year != date.today().year:
        text += ", " + str(d.year)
    return text

def back_url(new_id=None, deleted_id=None):
    sort = request.form.get("sort", "id")
    order = request.form.get("order", "desc")
    return url_for(
        "home",
        q=request.form.get("q") or None,
        status=request.form.get("status_filter") or None,
        sort=None if sort == "id" else sort,
        order=None if sort == "id" else order,
        new=new_id,
        deleted=deleted_id,
    )

def init_db():
    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS applications (id INTEGER PRIMARY KEY, company TEXT, position TEXT, status TEXT, remarks TEXT, applied_date TEXT, deleted_at TEXT)")
    conn.commit()
    conn.close()

init_db()

def purge_old(days=30):
    cutoff = (datetime.now() - timedelta(days=days)).isoformat(timespec="seconds")
    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM applications WHERE deleted_at IS NOT NULL AND deleted_at < ?", (cutoff,))
    conn.commit()
    conn.close()

@app.route("/")
def home():
    purge_old()
    sort = request.args.get("sort", "id")
    order = request.args.get("order", "desc")
    if sort not in ("id", "company", "position", "status", "applied_date"):
        sort = "id"
    if order not in ("asc", "desc"):
        order = "desc"

    q = request.args.get("q", "").strip()
    status_filter = request.args.get("status", "")
    new_id = request.args.get("new", type=int)
    deleted_id = request.args.get("deleted", type=int)

#    conditions = []
    conditions = ["deleted_at IS NULL"]
    params = []
    if q:
        conditions.append("(company LIKE ? OR position LIKE ? OR remarks LIKE ?)")
        params += [f"%{q}%"] * 3
    if status_filter:
        conditions.append("status = ?")
        params.append(status_filter)
    where = "WHERE " + " AND ".join(conditions) if conditions else ""

    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM applications {where} ORDER BY {sort} {order}", params)
    rows = cur.fetchall()

    cur.execute("SELECT status, COUNT(*) FROM applications WHERE deleted_at IS NULL GROUP BY status")
    counts = dict(cur.fetchall())
    total = sum(counts.values())
    cur.execute("SELECT COUNT(*) FROM applications WHERE deleted_at IS NOT NULL")
    trash_count = cur.fetchone()[0]
    conn.close()

    return render_template("index.html", rows=rows, statuses=STATUSES, today=date.today().isoformat(), sort=sort,
                           order=order, q=q, status_filter=status_filter, total=total, counts=counts, new_id=new_id, deleted_id=deleted_id, trash_count=trash_count)
@app.route("/add", methods=["POST"])
def add():
    company = request.form["company"]
    position = request.form["position"]
    status = request.form["status"]
    remarks = request.form["remarks"]
    applied_date = request.form["applied_date"]
    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute("INSERT INTO applications (company, position, status, remarks, applied_date) VALUES (?,?,?,?,?)", (company, position, status, remarks, applied_date))
    new_id = cur.lastrowid
    conn.commit()
    conn.close()
    return redirect(back_url(new_id))

@app.route("/edit/<int:app_id>", methods=["POST"])
def edit(app_id):
    company = request.form["company"]
    position = request.form["position"]
    status = request.form["status"]
    remarks = request.form["remarks"]
    applied_date = request.form["applied_date"]

    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute("UPDATE applications SET company = ?, position = ?, status = ?, remarks = ?, applied_date = ? WHERE id = ?", (company, position, status, remarks, applied_date, app_id))
    conn.commit()
    conn.close()
#    return redirect("/")
    return redirect(back_url(app_id))

@app.route("/delete/<int:app_id>", methods=["POST"])
def delete(app_id):
    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute("UPDATE applications SET deleted_at = ? WHERE id = ?", (datetime.now().isoformat(timespec="seconds"), app_id))
    conn.commit()
    conn.close()
    return redirect(back_url(deleted_id=app_id))

@app.route("/undo/<int:app_id>", methods=["POST"])
def undo(app_id):
    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute("UPDATE applications SET deleted_at = NULL WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()
    return redirect(back_url(new_id=app_id))

@app.route("/trash")
def trash():
    purge_old()
    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM applications WHERE deleted_at IS NOT NULL ORDER BY deleted_at DESC")
    rows = cur.fetchall()
    conn.close()
    return render_template("trash.html", rows=rows)

@app.route("/restore/<int:app_id>", methods=["POST"])
def restore(app_id):
    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute("UPDATE applications SET deleted_at = NULL WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("trash"))

@app.route("/purge/<int:app_id>", methods=["POST"])
def purge(app_id):
    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM applications WHERE id = ? AND deleted_at IS NOT NULL", (app_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("trash"))

@app.route("/export")
def export_csv():
    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute(
        "SELECT company, position, status, applied_date, remarks FROM applications WHERE deleted_at IS NULL ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Company", "Position", "Status", "Date applied", "Remarks"])
    writer.writerows(rows)

    data = "\ufeff" + output.getvalue()
    filename = f"job-applications-{date.today().isoformat()}.csv"
    return Response(
        data,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )

if __name__ == "__main__":
    app.run(debug=True, port=5001)