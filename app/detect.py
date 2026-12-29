import cv2
import os
import time
import numpy as np
from datetime import datetime
from database import SessionLocal, Log, Employee

db = SessionLocal()
FACES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "faces")

TODAY_START = datetime.combine(datetime.now().date(), datetime.min.time())
TODAY_END = datetime.combine(datetime.now().date(), datetime.max.time())

# Жүз аныктагычтар
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
recognizer = cv2.face.LBPHFaceRecognizer_create()

def train_system():
    employees = db.query(Employee).all()
    faces_data = []
    labels_data = []
    id_to_emp = {}

    print("\n==========================================")
    print(" SmartGate AI - Сүрөттөр текшерилүүдө...")

    for emp in employees:
        found_imgs = []
        if os.path.exists(FACES_DIR):
            for file in os.listdir(FACES_DIR):
                name_without_ext = os.path.splitext(file)[0].lower()
                emp_name_lower = emp.name.lower()
                
                if emp_name_lower == name_without_ext or emp_name_lower in name_without_ext:
                    if file.endswith(('.jpg', '.png', '.jpeg')):
                        found_imgs.append(os.path.join(FACES_DIR, file))

        # ⚠️ СҮРӨТҮ ЖОК БОЛСО -> СИСТЕМАГА КИРГИЗБЕЙТ
        if not found_imgs:
            print(f" ⚠️ СҮРӨТҮ ЖОК (Таанылбайт): {emp.name}")
            # Базадагы статусун да өчүрүп коёт
            emp.is_in_office = False
            db.commit()
            continue

        id_to_emp[emp.id] = emp

        for img_path in found_imgs:
            img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            if img is not None:
                detected = face_cascade.detectMultiScale(img, 1.1, 4)
                if len(detected) > 0:
                    for (x, y, w, h) in detected:
                        face_roi = cv2.resize(img[y:y+h, x:x+w], (200, 200))
                        faces_data.append(face_roi)
                        labels_data.append(emp.id)
                else:
                    face_roi = cv2.resize(img, (200, 200))
                    faces_data.append(face_roi)
                    labels_data.append(emp.id)
                print(f" -> Үйрөтүлдү: {emp.name} ({os.path.basename(img_path)})")

    print("==========================================\n")

    if len(faces_data) > 0:
        recognizer.train(faces_data, np.array(labels_data))
        print(f" Модель ийгиликтүү даяр! Тааныла турган кызматкерлер: {len(id_to_emp)}")
        return id_to_emp, True
    else:
        print(" Эскертүү: Тааныла турган бир да сүрөт табылган жок.")
        return {}, False

id_to_emp, is_trained = train_system()

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
last_seen = {}
seen_this_session = set()
ABSENCE_SECONDS = 15

# Камера кайра иштетилсе да, ошол күндөгү кирүү/чыгуу кайра жазылбасын.
today_logs = (
    db.query(Log)
    .filter(Log.timestamp >= TODAY_START, Log.timestamp <= TODAY_END)
    .filter(Log.log_type.in_(["CHECK_IN", "CHECK_OUT"]))
    .all()
)
checked_in_today = {log.user_name for log in today_logs if log.log_type == "CHECK_IN"}
checked_out_today = {log.user_name for log in today_logs if log.log_type == "CHECK_OUT"}

for employee in id_to_emp.values():
    employee.is_in_office = employee.name in checked_in_today and employee.name not in checked_out_today
db.commit()

# Таануу тактыгынын босогосу (75тен төмөн болсо гана тааныйт)
THRESHOLD = 75.0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Көлөкөлөрдү / кийимдеги сүрөттөрдү жүз деп албоо үчүн minNeighbors=8 кылынган
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=8, minSize=(90, 90))

    for (x, y, w, h) in faces:
        cam_face = cv2.resize(gray[y:y+h, x:x+w], (200, 200))
        
        detected_emp = None
        confidence_val = 999.0

        if is_trained:
            emp_id, confidence_val = recognizer.predict(cam_face)
            
            # Эгер модель тааныса ЖАНА анын сүрөтү папкада бар болсо
            if confidence_val < THRESHOLD and emp_id in id_to_emp:
                detected_emp = id_to_emp[emp_id]

        if detected_emp:
            user_name = detected_emp.name
            user_role = detected_emp.role
            color = (0, 255, 0) # Жашыл - Таанылды
            
            current_time = time.time()
            last_seen[user_name] = current_time
            seen_this_session.add(user_name)

            # Бир кирүү эпизодунда бир гана CHECK_IN жазылат.
            if user_name not in checked_in_today:
                detected_emp.is_in_office = True
                s_hour, s_minute = map(int, detected_emp.work_start_time.split(":"))
                start_min = s_hour * 60 + s_minute
                now_min = datetime.now().hour * 60 + datetime.now().minute
                delay = max(0, now_min - start_min)
                fine = delay * detected_emp.fine_per_minute

                new_log = Log(
                    user_name=detected_emp.name,
                    log_type="CHECK_IN",
                    timestamp=datetime.now(),
                    is_real=True,
                    confidence=float(max(0, 100 - confidence_val)),
                    delay_minutes=delay,
                    fine_amount=fine
                )
                db.add(new_log)
                db.commit()
                checked_in_today.add(user_name)
                print(f"[{datetime.now().strftime('%H:%M:%S')}] КИРДИ: {user_name} ({user_role})")

        else:
            user_name = "Таанылбады"
            user_role = "Бөтөн"
            color = (0, 0, 255) # Кызыл - Белгисиз (Сайтка сакталбайт)

        display_text = f"{user_name} ({user_role})"
        cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
        cv2.putText(frame, display_text, (x, y - 10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    # Кызматкер кадрдан ABSENCE_SECONDS убакыт көрүнбөсө гана CHECK_OUT жазылат.
    current_time = time.time()
    for employee in id_to_emp.values():
        if (
            employee.name in seen_this_session
            and employee.is_in_office
            and employee.name not in checked_out_today
            and current_time - last_seen.get(employee.name, 0) > ABSENCE_SECONDS
        ):
            employee.is_in_office = False
            db.add(Log(
                user_name=employee.name,
                log_type="CHECK_OUT",
                timestamp=datetime.now(),
                is_real=True,
                confidence=0.0,
                delay_minutes=0,
                fine_amount=0.0
            ))
            db.commit()
            checked_out_today.add(employee.name)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] ЧЫКТЫ: {employee.name}")

    cv2.imshow("SmartGate AI - Strict Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
db.close()