from extensions import db
from datetime import datetime

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    image = db.Column(db.String(200), nullable=True)           # image filename ya path
    specialty = db.Column(db.String(100), nullable=False)      # Cardiologist, Neurologist etc.
    experience = db.Column(db.Integer, nullable=False)         # years
    phone = db.Column(db.String(15), nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    salary = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Doctor {self.name} - {self.specialty}>"