import sqlite3
from flask import Flask, render_template, request, redirect
from datetime import date

app = Flask(__name__)
STATUSES = ["Applied", "Interviewing", "Offer", "Rejected"]

@app.route("/")
def home():
    sort = request.args.get("sort", "id")
    order = request.args.get("order", "desc")
    if sort not in ("id", "company", "position", "status", "applied_date"):
        sort = "id"
    if order not in ("asc", "desc"):
        order = "desc"

    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM applications ORDER BY {sort} {order}")
    rows = cur.fetchall()
    conn.close()
    return render_template("index.html", rows=rows, statuses=STATUSES, today=date.today().isoformat(), sort=sort,
                           order=order)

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
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/delete/<int:app_id>", methods=["POST"])
def delete(app_id):
    conn = sqlite3.connect("jobs.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()
    return redirect("/")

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
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True, port=5001)