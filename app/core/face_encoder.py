import cv2
import face_recognition
import numpy as np

def get_face_embedding(image_path):
    """
    Сүрөттү жүктөп, андагы жүздүн математикалык векторун (embedding) кайтарат.
    """
    # Сүрөттү жүктөө
    image = cv2.imread(image_path)
    if image is None:
        print("Сүрөт табылган жок!")
        return None
        
    # RGB форматына өткөрүү (face_recognition RGB менен иштейт)
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # Жүздүн координаттарын табуу
    face_locations = face_recognition.face_locations(rgb_image)
    
    if len(face_locations) == 0:
        print("Сүрөттөн адамдын жүзү табылган жок!")
        return None
        
    # Жүздү векторго (128 сандан турган массивге) айландыруу
    face_encodings = face_recognition.face_encodings(rgb_image, face_locations)
    
    # Биринчи табылган жүздүн векторун кайтаруу
    return face_encodings[0]

# ТЕСТ ТЕКШЕРҮҮ:
if __name__ == "__main__":
    # Бул жерге өзүңүздүн бир сүрөтүңүздү (мисалы, 'me.jpg') долбоордун папкасына салып туруп, атын жазыңыз
    # Вектор кандай чыгарын көрөбүз
    print("Векторлоштуруу функциясы даяр!")