from datetime import datetime, timezone
from extensions import db

class Appointment(db.Model):
    __tablename__ = "appointments"
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    appointment_date = db.Column(db.Date, nullable=False, index=True)
    appointment_time = db.Column(db.String(10))
    reason = db.Column(db.Text)
    status = db.Column(db.Enum("Scheduled", "Completed", "Cancelled", "No-show"), default="Scheduled", nullable=False)
    service_id = db.Column(db.Integer, db.ForeignKey("clinic_services.id"), nullable=True)
    assigned_doctor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    duration_minutes = db.Column(db.Integer, default=30, nullable=False)
    room_number = db.Column(db.String(30))
    priority = db.Column(db.Enum("Routine", "Urgent", "Emergency"), default="Routine", nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    patient = db.relationship("Patient", back_populates="appointments")
    service = db.relationship("ClinicService", back_populates="appointments")
    assigned_doctor = db.relationship("User", foreign_keys=[assigned_doctor_id])
