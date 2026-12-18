from datetime import datetime, timezone
from extensions import db

class MedicalRecord(db.Model):
    __tablename__ = "medical_records"
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    diagnosis = db.Column(db.Text, nullable=False)
    treatment = db.Column(db.Text)
    prescription = db.Column(db.Text)
    notes = db.Column(db.Text)
    record_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    service_id = db.Column(db.Integer, db.ForeignKey("clinic_services.id"), nullable=True)
    follow_up_date = db.Column(db.Date)
    blood_pressure = db.Column(db.String(20))
    temperature_c = db.Column(db.Numeric(4, 1))
    weight_kg = db.Column(db.Numeric(5, 2))
    height_cm = db.Column(db.Numeric(5, 2))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    patient = db.relationship("Patient", back_populates="medical_records")
    author = db.relationship("User")
    service = db.relationship("ClinicService")
