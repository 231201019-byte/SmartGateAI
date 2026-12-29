from app.database import SessionLocal, Employee

def create_employee(name, role, work_start_time, fine_per_minute):
    db = SessionLocal()
    
    # Кызматкер мурда кошулган экенин текшерүү
    existing = db.query(Employee).filter(Employee.name == name).first()
    if existing:
        print(f"⚠️ '{name}' атуу кызматкер базада мурда эле бар!")
        db.close()
        return

    # Жаңы кызматкерди базага кошуу
    new_emp = Employee(
        name=name,
        role=role,
        work_start_time=work_start_time,
        fine_per_minute=fine_per_minute
    )
    db.add(new_emp)
    db.commit()
    db.close()
    print(f"✅ Жаңы кызматкер ийгиликтүү кошулду: {name} ({role})")

if __name__ == "__main__":
    # МИСАЛ: Асан деген кызматкерди кошобуз (Графиги саат 09:00, штрафы мүнөтүнө 10 сом)
    create_employee(
        name="Apiza", 
        role="Backend Developer", 
        work_start_time="09:00", 
        fine_per_minute=10.0
    )