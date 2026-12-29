import cv2
from ultralytics import YOLO

# Расмий жана туруктуу модель. Биринчи иштетүүдө гана автоматтык түрдө толук жүктөлөт.
model = YOLO('yolov8n.pt') 

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Камера ачылган жок!")
    exit()

print("Жүздү/адамды таануу башталды... Чыгуу үчүн 'q' баскычын басыңыз.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Кадр алуу мүмкүн болгон жок.")
        break
        
    # Кадрды модель аркылуу текшерүү
    results = model(frame, verbose=False)
    
    for r in results:
        boxes = r.boxes
        for box in boxes:
            # Класс IDсин алуу (0 - бул адам/person)
            cls = int(box.cls[0])
            
            if cls == 0:  
                x1, y1, x2, y2 = box.xyxy[0]
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                
                conf = float(box.conf[0])
                
                if conf > 0.4:  # 40%дан жогору ишенимдүүлүк
                    # Экранга жашыл рамка чийүү
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    
                    label = f"Адам: {conf:.2f}"
                    cv2.putText(frame, label, (x1, y1 - 10), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
    cv2.imshow('SmartGate AI - Face Detection', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()