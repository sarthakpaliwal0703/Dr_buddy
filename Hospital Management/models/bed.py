from extensions import db


class Bed(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ward = db.Column(db.String(50), nullable=False)
    bed_number = db.Column(db.String(20), unique=True, nullable=False)
    status = db.Column(db.String(20), default='available')  # available / occupied
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=True)

    # Relationship
    patient = db.relationship('Patient', backref='bed', uselist=False)

    def __repr__(self):
        return f"<Bed {self.bed_number} - {self.ward} ({self.status})>"