"""Populate each of the five project tables with 10 realistic demo rows.

Run only against a development/demo database:
    python seed_demo.py
Demo password for all generated staff accounts: ClinicDemo!2026
Change or delete these accounts before using real data.
"""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from app import app, db
from models import User, Patient, Appointment, MedicalRecord, ClinicService

with app.app_context():
    db.create_all()

    if ClinicService.query.count() == 0:
        services = [
            ("SRV001", "General Consultation", "Routine primary care consultation", "Consultation", "350.00"),
            ("SRV002", "Pediatric Consultation", "Child health assessment", "Consultation", "450.00"),
            ("SRV003", "Blood Pressure Check", "Blood pressure screening", "Screening", "100.00"),
            ("SRV004", "Complete Blood Count", "Basic hematology laboratory test", "Laboratory", "500.00"),
            ("SRV005", "Blood Sugar Test", "Fasting or random blood glucose", "Laboratory", "180.00"),
            ("SRV006", "Wound Care", "Cleaning and dressing of minor wounds", "Treatment", "250.00"),
            ("SRV007", "Vaccination", "Routine immunization service", "Preventive", "300.00"),
            ("SRV008", "Dental Screening", "Basic oral health assessment", "Screening", "200.00"),
            ("SRV009", "Follow-up Consultation", "Review of previous diagnosis", "Consultation", "250.00"),
            ("SRV010", "Health Certificate", "General medical assessment", "Certification", "400.00"),
        ]
        for code, name, desc, category, fee in services:
            db.session.add(ClinicService(service_code=code, service_name=name, description=desc,
                category=category, base_fee=Decimal(fee), duration_minutes=30,
                is_active=True, requires_doctor=True, room_number="Room 1"))
        db.session.commit()

    if User.query.count() == 0:
        roles = ["admin", "doctor", "doctor", "clerk", "clerk", "doctor", "clerk", "doctor", "clerk", "clerk"]
        for i, role in enumerate(roles, 1):
            u = User(full_name=f"Demo Staff {i}", username=f"demo_staff_{i}",
                email=f"staff{i}@clinic-demo.local", role=role, phone_number=f"09{i:09d}",
                job_title=role.title(), department="Clinic Operations")
            u.set_password("ClinicDemo!2026")
            db.session.add(u)
        db.session.commit()

    if Patient.query.count() == 0:
        sample = [
            ("PT-1001","Ana","M.","Reyes","Female","1992-04-12"),
            ("PT-1002","Jose","","Santos","Male","1985-08-21"),
            ("PT-1003","Maria","L.","Cruz","Female","2001-01-09"),
            ("PT-1004","Carlo","","Mendoza","Male","1978-11-30"),
            ("PT-1005","Lea","P.","Garcia","Female","1996-06-17"),
            ("PT-1006","Mark","","Dela Rosa","Male","1990-02-25"),
            ("PT-1007","Sofia","A.","Bautista","Female","2015-09-03"),
            ("PT-1008","Ramon","","Aquino","Male","1969-12-14"),
            ("PT-1009","Isabel","T.","Villanueva","Female","1988-03-28"),
            ("PT-1010","Daniel","","Navarro","Male","2004-07-05"),
        ]
        for no, first, middle, last, sex, birth in sample:
            db.session.add(Patient(patient_number=no, first_name=first, middle_name=middle or None,
                last_name=last, sex=sex, birth_date=date.fromisoformat(birth),
                address="Iriga City, Camarines Sur", contact_number="09XX-XXX-XXXX"))
        db.session.commit()

    if Appointment.query.count() == 0:
        patients = Patient.query.order_by(Patient.id).limit(10).all()
        services = ClinicService.query.order_by(ClinicService.id).limit(10).all()
        doctors = User.query.filter_by(role="doctor").order_by(User.id).all()
        for i, patient in enumerate(patients):
            db.session.add(Appointment(patient_id=patient.id,
                appointment_date=date.today() + timedelta(days=i),
                appointment_time=f"{8 + i % 8:02d}:00", reason="General health consultation",
                status="Scheduled", service_id=services[i].id,
                assigned_doctor_id=doctors[i % len(doctors)].id if doctors else None,
                duration_minutes=30, room_number=f"Room {i % 3 + 1}",
                priority="Routine"))
        db.session.commit()

    if MedicalRecord.query.count() == 0:
        patients = Patient.query.order_by(Patient.id).limit(10).all()
        doctors = User.query.filter_by(role="doctor").order_by(User.id).all()
        services = ClinicService.query.order_by(ClinicService.id).limit(10).all()
        for i, patient in enumerate(patients):
            db.session.add(MedicalRecord(patient_id=patient.id,
                diagnosis="Routine check-up; no acute concern reported",
                treatment="General health advice and monitoring",
                prescription="As directed by attending clinician",
                notes="Synthetic classroom demonstration record; not real patient data.",
                author_id=doctors[i % len(doctors)].id if doctors else None,
                service_id=services[i].id, blood_pressure="120/80",
                temperature_c=Decimal("36.7"), weight_kg=Decimal("60.00"),
                height_cm=Decimal("165.00")))
        db.session.commit()

    print("Demo database is ready.")
    print("Counts:", {model.__tablename__: model.query.count() for model in
        (User, Patient, Appointment, MedicalRecord, ClinicService)})
    print("Demo staff password: ClinicDemo!2026")
