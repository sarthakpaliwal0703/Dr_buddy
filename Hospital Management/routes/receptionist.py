from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models.patient import Patient
from models.bed import Bed
from models.activity import ActivityLog
import pickle

receptionist_bp = Blueprint('receptionist', __name__, url_prefix='/receptionist')

# Load ML Model
ml_model = None
vectorizer = None

try:
    with open('models/ml_doctor_model.pkl', 'rb') as f:
        ml_model = pickle.load(f)
    with open('models/vectorizer.pkl', 'rb') as f:
        vectorizer = pickle.load(f)
except Exception as e:
    print("Warning: ML Model not loaded -", e)


@receptionist_bp.before_request
@login_required
def restrict_to_receptionist():
    if current_user.role != 'receptionist':
        flash('Receptionist access only!', 'danger')
        return redirect(url_for('auth.login'))


@receptionist_bp.route('/dashboard')
def dashboard():
    total_patients_today = Patient.query.filter(Patient.registration_date >= db.func.current_date()).count()
    waiting_patients = Patient.query.filter_by(status='Waiting').count()

    return render_template('receptionist_dashboard.html',
                           total_patients_today=total_patients_today,
                           waiting_patients=waiting_patients)


@receptionist_bp.route('/register_patient', methods=['GET', 'POST'])
def register_patient():
    suggested_doctor = None
    available_beds = Bed.query.filter_by(status='available').all()   # Yeh line important hai

    if request.method == 'POST':
        name = request.form.get('name')
        age = int(request.form.get('age'))
        gender = request.form.get('gender')
        phone = request.form.get('phone')
        address = request.form.get('address')
        symptoms = request.form.get('symptoms')
        bed_id = request.form.get('bed_id')

        # ML Suggestion
        if ml_model and vectorizer and symptoms and symptoms.strip():
            try:
                symptoms_vec = vectorizer.transform([symptoms.lower()])
                suggested_doctor = ml_model.predict(symptoms_vec)[0]
            except:
                suggested_doctor = "General Physician"

        new_patient = Patient(
            name=name,
            age=age,
            gender=gender,
            phone=phone,
            address=address,
            symptoms=symptoms,
            suggested_doctor=suggested_doctor,
            status='Waiting'
        )

        db.session.add(new_patient)
        db.session.flush()   # ID generate karne ke liye

        # Bed Allotment (Optional)
        if bed_id and bed_id != "":
            bed = Bed.query.get(bed_id)
            if bed and bed.status == 'available':
                bed.status = 'occupied'
                bed.patient_id = new_patient.id
                new_patient.status = 'Admitted'   # Agar bed allot hua toh status Admitted

        db.session.commit()

        # Activity Log
        bed_info = f" with Bed {bed.bed_number}" if bed_id and bed_id != "" else ""
        activity = ActivityLog(
            activity_type="Patient Registered",
            description=f"New patient: {name} ({age} years){bed_info} - Suggested: {suggested_doctor}"
        )
        db.session.add(activity)
        db.session.commit()

        flash(f'Patient {name} registered successfully! with suggestion {suggested_doctor}', 'success')
        return redirect(url_for('receptionist.dashboard'))

    return render_template('patient_register.html',
                           available_beds=available_beds,
                           suggested_doctor=None)