# Башындагы 'from app.database import...' дегенди 'from database import...' деп алмаштырыңыз:
from database import SessionLocal, Employee, Base, engine

Base.metadata.create_all(bind=engine)
db = SessionLocal()

sample_employees = [
    Employee(name="Apiza", role="Lead Developer", work_start_time="08:00", fine_per_minute=20.0),
    Employee(name="Kyzmatker", role="Office Manager", work_start_time="09:00", fine_per_minute=10.0),
    Employee(name="Bermet", role="HR Specialist", work_start_time="09:30", fine_per_minute=15.0),
    Employee(name="Atai", role="UI/UX Designer", work_start_time="10:00", fine_per_minute=10.0),
]

for emp in sample_employees:
    existing = db.query(Employee).filter(Employee.name == emp.name).first()
    if not existing:
        db.add(emp)

db.commit()
db.close()
print("Кызматкерлер базага ийгиликтүү кошулду!")