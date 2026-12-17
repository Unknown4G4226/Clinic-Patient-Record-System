from extensions import db
class Appointment(db.Model):
    __tablename__ = "appointments"
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    appointment_date = db.Column(db.Date, nullable=False, index=True)
    appointment_time = db.Column(db.String(10))
    reason = db.Column(db.Text)
    status = db.Column(db.Enum("Scheduled", "Completed", "Cancelled", "No-show"), default="Scheduled", nullable=False)
    patient = db.relationship("Patient", back_populates="appointments")
