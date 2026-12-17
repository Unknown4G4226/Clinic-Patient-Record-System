from datetime import datetime, timezone
from extensions import db
class Patient(db.Model):
    __tablename__ = "patients"
    id = db.Column(db.Integer, primary_key=True)
    patient_number = db.Column(db.String(30), unique=True, nullable=False, index=True)
    first_name = db.Column(db.String(100), nullable=False)
    middle_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100), nullable=False)
    sex = db.Column(db.String(20))
    birth_date = db.Column(db.Date)
    address = db.Column(db.Text)
    contact_number = db.Column(db.String(30))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    appointments = db.relationship("Appointment", back_populates="patient", cascade="all, delete-orphan")
    medical_records = db.relationship("MedicalRecord", back_populates="patient", cascade="all, delete-orphan")
    @property
    def full_name(self):
        return " ".join(x for x in [self.first_name, self.middle_name, self.last_name] if x)
