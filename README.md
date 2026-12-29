# SmartGate AI

Камера аркылуу кызматкерлерди жүзүнөн таанып, алардын келген-кеткен убактысын автоматтык түрдө каттаган жана кечигүүлөр үчүн айып пулду эсептеген система.

## Мүмкүнчүлүктөрү

- **Жүз таануу** — OpenCV (Haar cascade + LBPH) менен камерадагы кызматкерди `app/faces/` папкасындагы сүрөттөрү боюнча тааныйт.
- **Кирүү / чыгуу журналы** — кызматкер биринчи көрүнгөндө `CHECK_IN`, кадрдан 15 секунддан ашык жоголгондо `CHECK_OUT` жазылат. Күнүнө бирден гана жазуу сакталат.
- **Кечигүү жана айып пул** — ар бир кызматкердин иш башталган убактысы жана мүнөтүнө айып пулу бар; кечиккен мүнөттөр автоматтык эсептелет.
- **Веб-панель** — бүгүнкү журнал, азыр офисте отургандар, кечиккендер жана айлык отчет.
- **CSV экспорт** — айлык отчетту (иштеген күндөр, жалпы саат) Excel'де ачылуучу файл катары жүктөп алуу.
- **Тажрыйба модулдары** — YOLOv8 менен адамды аныктоо жана жөнөкөй anti-spoofing (жасалма сүрөттү аныктоо) текшерүүсү (`app/core/`).

## Технологиялар

Python · FastAPI · Uvicorn · SQLAlchemy · SQLite · OpenCV · Ultralytics YOLOv8 · HTML/JS

## Долбоордун түзүлүшү

```
SmartGateAI/
├── add_employee.py          # Базага бир кызматкер кошуу
├── yolov8n.pt               # YOLOv8 nano модели
├── smartgate.db             # SQLite базасы (веб-сервер колдонот)
└── app/
    ├── main.py              # FastAPI сервер жана API
    ├── detect.py            # Камера менен жүз таануу (негизги скрипт)
    ├── database.py          # Маалымат базасынын моделдери
    ├── seed_users.py        # Мисал кызматкерлерди кошуу
    ├── index.html           # Веб-панель
    ├── templates/index.html
    ├── faces/               # Кызматкерлердин сүрөттөрү (<Аты>.jpg)
    └── core/
        ├── camera_test.py           # Камераны текшерүү
        ├── face_detection_test.py   # YOLOv8 менен адамды аныктоо
        ├── face_encoder.py          # face_recognition менен жүз векторлору
        └── smart_recognizer.py      # YOLO + anti-spoofing + базага жазуу
```

## Орнотуу

Python 3.10+ жана веб-камера керек.

```powershell
git clone https://github.com/231201019-byte/SmartGateAI.git
cd SmartGateAI
python -m venv venv
venv\Scripts\activate
pip install fastapi uvicorn sqlalchemy numpy opencv-contrib-python ultralytics
```

> `cv2.face` (LBPH таануучу) үчүн `opencv-contrib-python` пакети керек.
> `app/core/face_encoder.py` колдонуу үчүн кошумча `pip install face_recognition` керек.

## Колдонуу

### 1. Кызматкерлерди кошуу

`add_employee.py` ичиндеги маалыматты өзгөртүп иштетиңиз:

```powershell
python add_employee.py
```

Же мисал кызматкерлерди кошуу:

```powershell
cd app
python seed_users.py
```

Андан кийин ар бир кызматкердин сүрөтүн `app/faces/` папкасына анын аты менен салыңыз (мисалы, `Apiza.jpg`). Сүрөтү жок кызматкер таанылбайт.

### 2. Камераны иштетүү

```powershell
cd app
python detect.py
```

Таанылган кызматкер жашыл, белгисиз адам кызыл рамка менен көрсөтүлөт. Чыгуу үчүн `q` баскычын басыңыз.

### 3. Веб-панелди ачуу

Долбоордун негизги папкасынан:

```powershell
uvicorn app.main:app --reload
```

Браузерден ачыңыз: http://127.0.0.1:8000

## API

| Метод | Дарек | Сүрөттөмө |
|---|---|---|
| GET | `/` | Веб-панель |
| GET | `/api/logs` | Бүгүнкү журнал жана жалпы айып пул |
| GET | `/api/present-employees` | Азыр офисте отургандар |
| GET | `/api/today-late` | Бүгүн кечиккендер |
| GET | `/api/monthly-report` | Учурдагы айдын отчету |
| GET | `/export/monthly_report` | Айлык отчет CSV форматында |

FastAPI'дин автоматтык документациясы: http://127.0.0.1:8000/docs

## Маалымат базасы

- **employees** — аты, кызматы, иш башталган/аяктаган убакыт, мүнөтүнө айып пул, офистеби же жокпу.
- **logs** — кызматкердин аты, жазуунун түрү (`CHECK_IN`, `CHECK_OUT`, `SECURITY_ALERT`), убакыт, таануу тактыгы, кечигүү мүнөттөрү, айып пул.
- **admins** — администраторлор.
