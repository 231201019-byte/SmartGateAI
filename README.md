# SmartGate AI

A camera-based attendance system that recognizes employees by their face, automatically logs when they arrive and leave, and calculates fines for being late.

## Features

- **Face recognition** — uses OpenCV (Haar cascade + LBPH) to recognize employees on camera from their photos in `app/faces/`.
- **Check-in / check-out log** — a `CHECK_IN` is recorded when an employee is first seen, and a `CHECK_OUT` when they have been out of frame for more than 15 seconds. Only one of each is stored per day.
- **Lateness and fines** — each employee has a work start time and a fine per minute; minutes late are calculated automatically.
- **Web dashboard** — today's log, who is in the office right now, who was late, and a monthly report.
- **CSV export** — download the monthly report (days worked, total hours) as a file that opens in Excel.
- **Experimental modules** — person detection with YOLOv8 and a simple anti-spoofing (fake photo) check (`app/core/`).

## Tech stack

Python · FastAPI · Uvicorn · SQLAlchemy · SQLite · OpenCV · Ultralytics YOLOv8 · HTML/JS

## Project structure

```
SmartGateAI/
├── add_employee.py          # Add a single employee to the database
├── requirements.txt         # Python dependencies
├── yolov8n.pt               # YOLOv8 nano model
├── smartgate.db             # SQLite database (used by the web server)
└── app/
    ├── main.py              # FastAPI server and API
    ├── detect.py            # Face recognition from the camera (main script)
    ├── database.py          # Database models
    ├── seed_users.py        # Add sample employees
    ├── index.html           # Web dashboard
    ├── templates/index.html
    ├── faces/               # Employee photos (<Name>.jpg)
    └── core/
        ├── camera_test.py           # Camera test
        ├── face_detection_test.py   # Person detection with YOLOv8
        ├── face_encoder.py          # Face embeddings with face_recognition
        └── smart_recognizer.py      # YOLO + anti-spoofing + database logging
```

## Installation

Requires Python 3.10+ and a webcam.

```powershell
git clone https://github.com/231201019-byte/SmartGateAI.git
cd SmartGateAI
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

> The LBPH recognizer (`cv2.face`) needs the `opencv-contrib-python` package. If `opencv-python` is already installed, uninstall it first: `pip uninstall opencv-python`.
> To use `app/core/face_encoder.py`, also run `pip install face_recognition`.

## Usage

### 1. Add employees

Edit the details in `add_employee.py` and run it:

```powershell
python add_employee.py
```

Or add the sample employees:

```powershell
cd app
python seed_users.py
```

Then put each employee's photo in `app/faces/`, named after them (for example `Apiza.jpg`). Employees without a photo are not recognized.

### 2. Start the camera

```powershell
cd app
python detect.py
```

Recognized employees are shown with a green box, unknown people with a red box. Press `q` to quit.

### 3. Open the web dashboard

From the project root:

```powershell
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000 in your browser.

## API

| Method | Path | Description |
|---|---|---|
| GET | `/` | Web dashboard |
| GET | `/api/logs` | Today's log and total fines |
| GET | `/api/present-employees` | Employees currently in the office |
| GET | `/api/today-late` | Employees who were late today |
| GET | `/api/monthly-report` | Report for the current month |
| GET | `/export/monthly_report` | Monthly report as CSV |

FastAPI's interactive docs: http://127.0.0.1:8000/docs

## Database

- **employees** — name, role, work start/end time, fine per minute, whether they are in the office.
- **logs** — employee name, entry type (`CHECK_IN`, `CHECK_OUT`, `SECURITY_ALERT`), timestamp, recognition confidence, minutes late, fine amount.
- **admins** — administrator accounts.
