from extensions import db
from datetime import datetime


class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    phone = db.Column(db.String(15))
    address = db.Column(db.Text)

    symptoms = db.Column(db.Text, nullable=False)  # Important for ML
    suggested_doctor = db.Column(db.String(100))  # ML se aayega
    assigned_doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=True)

    status = db.Column(db.String(20), default='Waiting')  # Waiting, Admitted, Discharged
    registration_date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Patient {self.name} ({self.age}y) - {self.status}>"