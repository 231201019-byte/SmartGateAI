import os
import csv
import io
from datetime import datetime

from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from .database import SessionLocal, Log, Employee

app = FastAPI(title="SmartGate AI")

# 1. HTML жана Фронтенд файлдарын ушул куржундан көрсөтүү жөндөөсү
# (index.html, script.js, style.css сыяктуу файлдарды ачат)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)

# Static файлдарды кошуу (эгер static же frontend папкаңыз болсо)
app.mount("/static", StaticFiles(directory=BASE_DIR), name="static")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 2. Башкы дарекке (http://127.0.0.1:8000) киргенде index.html'ди ачуу
@app.get("/")
def read_index():
    # Биринчи app/index.html текшерилет, таппаса негизги папкадан издейт
    app_index = os.path.join(BASE_DIR, "index.html")
    root_index = os.path.join(PROJECT_DIR, "index.html")
    
    if os.path.exists(app_index):
        return FileResponse(app_index)
    elif os.path.exists(root_index):
        return FileResponse(root_index)
    else:
        return {"error": "index.html файлы табылган жок! Файлды app/ папкасына коюңуз."}

# 3. API Журналдар
@app.get("/api/logs")
def get_logs(db: Session = Depends(get_db)):
    today = datetime.now().date()
    logs = (
        db.query(Log)
        .filter(Log.timestamp >= datetime.combine(today, datetime.min.time()))
        .filter(Log.timestamp < datetime.combine(today, datetime.max.time()))
        .order_by(Log.id.desc())
        .all()
    )
    unique_events = {}
    for log in logs:
        if log.log_type not in ("CHECK_IN", "CHECK_OUT"):
            unique_events[log.id] = log
            continue
        key = (log.user_name, log.timestamp.date(), log.log_type)
        current = unique_events.get(key)
        if current is None or (
            log.log_type == "CHECK_IN" and log.timestamp < current.timestamp
        ) or (
            log.log_type == "CHECK_OUT" and log.timestamp > current.timestamp
        ):
            unique_events[key] = log
    logs = sorted(unique_events.values(), key=lambda log: log.id, reverse=True)
    result = []
    total_fines = sum(l.fine_amount for l in logs if l.fine_amount)
    
    for log in logs:
        emp = db.query(Employee).filter(Employee.name == log.user_name).first()
        role_display = emp.role if emp else "Кызматкер"
        
        result.append({
            "ID": log.id,
            "Аты-жөнү": log.user_name,
            "Кызматы": role_display,
            "Графиги": f"{emp.work_start_time if emp else '09:00'} - 18:00",
            "Убактысы": log.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "Түрү": log.log_type,
            "Кечигүү": f"{log.delay_minutes} мин" if log.delay_minutes > 0 else "Иш аяктады" if log.log_type == "CHECK_OUT" else "Убагында",
            "Айып пул": f"{log.fine_amount} сом" if log.fine_amount > 0 else "-",
            "Чыныгылык (Real)": "Чыныгы" if log.is_real else "Fake!"
        })
        
    return {
        "жалпы_жазуулар": len(logs),
        "жалпы_айып_пул": total_fines,
        "журнал": result
    }

# 4. API Офистегилер
@app.get("/api/present-employees")
def get_present_employees(db: Session = Depends(get_db)):
    result = []
    today = datetime.now().date()

    for emp in db.query(Employee).all():
        latest_log = (
            db.query(Log)
            .filter(Log.user_name == emp.name, Log.log_type.in_(["CHECK_IN", "CHECK_OUT"]))
            .filter(Log.timestamp >= datetime.combine(today, datetime.min.time()))
            .filter(Log.timestamp < datetime.combine(today, datetime.max.time()))
            .order_by(Log.timestamp.desc())
            .first()
        )
        if not latest_log or latest_log.log_type != "CHECK_IN":
            continue
        result.append({
            "id": emp.id,
            "name": emp.name,
            "role": emp.role,
            "work_start_time": emp.work_start_time,
            "work_end_time": emp.work_end_time,
        })

    return result


@app.get("/api/today-late")
def get_today_late(db: Session = Depends(get_db)):
    today = datetime.now().date()
    logs = (
        db.query(Log)
        .filter(Log.timestamp >= datetime.combine(today, datetime.min.time()))
        .filter(Log.timestamp < datetime.combine(today, datetime.max.time()))
        .filter(Log.log_type == "CHECK_IN", Log.delay_minutes > 0)
        .order_by(Log.delay_minutes.desc())
        .all()
    )
    first_late_by_employee = {}
    for log in logs:
        current = first_late_by_employee.get(log.user_name)
        if current is None or log.timestamp < current.timestamp:
            first_late_by_employee[log.user_name] = log
    logs = sorted(first_late_by_employee.values(), key=lambda log: log.delay_minutes, reverse=True)

    return [
        {
            "name": log.user_name,
            "minutes_late": log.delay_minutes,
            "time": log.timestamp.strftime("%H:%M:%S"),
            "fine": log.fine_amount or 0,
        }
        for log in logs
    ]


@app.get("/api/monthly-report")
def get_monthly_report(db: Session = Depends(get_db)):
    now = datetime.now()
    month_start = datetime(now.year, now.month, 1)
    next_month = datetime(now.year + (now.month == 12), 1 if now.month == 12 else now.month + 1, 1)
    logs = (
        db.query(Log)
        .filter(Log.timestamp >= month_start, Log.timestamp < next_month)
        .filter(Log.log_type.in_(["CHECK_IN", "CHECK_OUT"]))
        .order_by(Log.timestamp)
        .all()
    )
    sessions = {}

    for log in logs:
        key = (log.user_name, log.timestamp.date())
        session = sessions.setdefault(key, {"in": None, "out": None})
        if log.log_type == "CHECK_IN" and (session["in"] is None or log.timestamp < session["in"]):
            session["in"] = log.timestamp
        elif log.log_type == "CHECK_OUT" and (session["out"] is None or log.timestamp > session["out"]):
            session["out"] = log.timestamp

    report = {}
    for (name, day), session in sessions.items():
        worked_seconds = (
            (session["out"] - session["in"]).total_seconds()
            if session["in"] is not None and session["out"] is not None
            else 0
        )
        row = report.setdefault(name, {"name": name, "days": 0, "hours": 0.0})
        if worked_seconds > 0:
            row["days"] += 1
            row["hours"] += worked_seconds / 3600

    return [
        {**row, "hours": round(row["hours"], 2)}
        for row in sorted(report.values(), key=lambda item: item["name"])
    ]


@app.get("/export/monthly_report")
def export_monthly_report(db: Session = Depends(get_db)):
    report = get_monthly_report(db)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Кызматкер", "Иштеген күндөр", "Жалпы саат"])
    for row in report:
        writer.writerow([row["name"], row["days"], row["hours"]])

    return StreamingResponse(
        iter([output.getvalue().encode("utf-8-sig")]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=monthly_report.csv"},
    )