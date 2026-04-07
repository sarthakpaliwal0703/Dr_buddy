from extensions import db
from datetime import datetime


class Staff(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)
    designation = db.Column(db.String(50), nullable=False)  # Nurse, Ward Boy, Technician, etc.
    gender = db.Column(db.String(10))
    phone = db.Column(db.String(15), nullable=False)
    email = db.Column(db.String(120), unique = True, nullable=True)
    salary = db.Column(db.Float, nullable=False)
    shift = db.Column(db.String(20))  # Morning, Evening, Night
    join_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='Active')  # Active / Inactive

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Staff {self.name} - {self.designation}>"