import cv2

# Бул сапты гана калтырыңыз (мурунку ката берген сапты өчүрүңүз)
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        print("Камерадан кадр алынган жок!")
        break
        
    cv2.imshow('SmartGate AI - Камера Стриминг', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()