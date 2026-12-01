"""app.py - Step 4: Flask dashboard to view students and attendance reports."""
import csv
import io
from datetime import date

from flask import Flask, Response, render_template, request

from database import get_conn, init_db

app = Flask(__name__)
init_db()


def attendance_for(day):
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT s.roll_no, s.name, s.course, a.date, a.time
        FROM attendance a JOIN students s ON s.id = a.student_id
        WHERE a.date = ?
        ORDER BY a.time
        """,
        (day,),
    ).fetchall()
    conn.close()
    return rows


@app.route("/")
def index():
    today = date.today().strftime("%Y-%m-%d")
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    conn.close()
    present = len(attendance_for(today))
    return render_template(
        "index.html", today=today, total=total, present=present, absent=max(total - present, 0)
    )


@app.route("/students")
def students():
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT s.id, s.roll_no, s.name, s.course,
               (SELECT COUNT(*) FROM attendance a WHERE a.student_id = s.id) AS days_present
        FROM students s ORDER BY s.roll_no
        """
    ).fetchall()
    conn.close()
    return render_template("students.html", students=rows)


@app.route("/report")
def report():
    day = request.args.get("date") or date.today().strftime("%Y-%m-%d")
    return render_template("report.html", day=day, rows=attendance_for(day))


@app.route("/export")
def export():
    day = request.args.get("date") or date.today().strftime("%Y-%m-%d")
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Roll No", "Name", "Course", "Date", "Time"])
    for r in attendance_for(day):
        writer.writerow([r["roll_no"], r["name"], r["course"], r["date"], r["time"]])
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename=attendance_{day}.csv"},
    )


if __name__ == "__main__":
    app.run(debug=True)
