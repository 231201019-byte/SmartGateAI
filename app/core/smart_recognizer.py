import cv2
import numpy as np
from ultralytics import YOLO
from datetime import datetime, time
import sys
sys.path.append("c:/Users/User/SmartGateAI/app") # Базаны көрүү үчүн жол кошуу
from database import SessionLocal, Log

# 1. Модель жана База сессиясы
model = YOLO('yolov8n.pt')
db = SessionLocal()

# 2. Убакыт логикасы
WORK_START_TIME = time(9, 0)
last_check_time = None
COOLDOWN_SECONDS = 10

cap = cv2.VideoCapture(0)
print("SmartGate AI: Базага жазуу тутуму иштеди...")

while True:
    ret, frame = cap.read()
    if not ret:
        break
        
    results = model(frame, verbose=False)
    current_time_now = datetime.now()
    
    for r in results:
        boxes = r.boxes
        for box in boxes:
            cls = int(box.cls[0])
            
            if cls == 0:  # Адам табылса
                x1, y1, x2, y2 = box.xyxy[0]
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                conf = float(box.conf[0])
                
                if conf > 0.4:
                    # --- ANTI-SPOOFING ТЕКШЕРҮҮ ---
                    face_roi = frame[max(0, y1):min(frame.shape[0], y2), max(0, x1):min(frame.shape[1], x2)]
                    is_real = True
                    if face_roi.size > 0:
                        gray_face = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
                        if cv2.Laplacian(gray_face, cv2.CV_64F).var() < 100:
                            is_real = False

                    # Таймаут текшерүү
                    if last_check_time is None or (current_time_now - last_check_time).total_seconds() > COOLDOWN_SECONDS:
                        last_check_time = current_time_now
                        
                        # Базага жазуу үчүн жаңы объект түзүү
                        new_log = Log(
                            confidence=conf,
                            is_real=is_real,
                            timestamp=current_time_now
                        )

                        if is_real:
                            new_log.user_name = "Kyzmatker"
                            new_log.log_type = "CHECK_IN"
                            color = (0, 255, 0)
                            
                            if current_time_now.time() > WORK_START_TIME:
                                start_datetime = datetime.combine(current_time_now.date(), WORK_START_TIME)
                                new_log.delay_minutes = int((current_time_now - start_datetime).total_seconds() / 60)
                            
                            print(f"[БАЗАГА ЖАЗЫЛДЫ]: Кызматкер кирди. Кечигүү: {new_log.delay_minutes} мүнөт")
                        else:
                            new_log.user_name = "Жат Киши (Fake)"
                            new_log.log_type = "SECURITY_ALERT"
                            color = (0, 0, 255)
                            print("[БАЗАГА ЖАЗЫЛДЫ - ЭСКЕРТҮҮ]: Коопсуздук коркунучу! Жасалма сүрөт!")

                        # Маалыматты базага сактоо
                        db.add(new_log)
                        db.commit()

                    # Экранга көрсөтүү
                    name = "Kyzmatker" if is_real else "ALERT: FAKE!"
                    color = (0, 255, 0) if is_real else (0, 0, 255)
                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(frame, name, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
    cv2.imshow('SmartGate AI - Database Integration', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
db.close()