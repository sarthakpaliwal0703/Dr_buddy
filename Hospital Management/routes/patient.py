from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from extensions import db
from models.patient import Patient
from models.doctor import Doctor
from models.bed import Bed
from models.appointment import Appointment
from models.activity import ActivityLog      # ← Yeh line add ki
from datetime import datetime

patient_bp = Blueprint('patient', __name__, url_prefix='/patient')

@patient_bp.before_request
@login_required
def restrict_to_logged_in():
    pass


@patient_bp.route('/patients')
def list_patients():
    search = request.args.get('search', '').strip()

    query = Patient.query

    if search:
        query = query.filter(
            Patient.name.ilike(f'%{search}%') |
            Patient.phone.ilike(f'%{search}%')
        )

    patients = query.order_by(Patient.registration_date.desc()).all()

    return render_template('patient_list.html',
                           patients=patients,
                           search=search)


# ====================== GIVE APPOINTMENT ======================
@patient_bp.route('/give_appointment/<int:patient_id>', methods=['GET', 'POST'])
def give_appointment(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    doctors = Doctor.query.all()
    available_beds = Bed.query.filter_by(status='available').all()

    if request.method == 'POST':
        doctor_id = request.form.get('doctor_id')
        appointment_date_str = request.form.get('appointment_date')
        appointment_time_str = request.form.get('appointment_time')
        notes = request.form.get('notes')
        bed_id = request.form.get('bed_id')

        try:
            appointment_date = datetime.strptime(appointment_date_str, '%Y-%m-%d').date()
            appointment_time = datetime.strptime(appointment_time_str, '%H:%M').time()
        except ValueError:
            flash('Invalid date or time format!', 'danger')
            return redirect(url_for('patient.give_appointment', patient_id=patient_id))

        new_appointment = Appointment(
            patient_id=patient.id,
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            notes=notes or ""
        )

        # Bed Allotment (Optional)
        if bed_id and bed_id != "":
            bed = Bed.query.get(bed_id)
            if bed and bed.status == 'available':
                bed.status = 'occupied'
                bed.patient_id = patient.id
                patient.status = 'Appointed'
            else:
                patient.status = 'Appointed'
        else:
            patient.status = 'Appointed'

        db.session.add(new_appointment)
        db.session.commit()

        flash(f'Appointment scheduled successfully for {patient.name}!', 'success')
        return redirect(url_for('patient.list_patients'))

    return render_template('give_appointment.html',
                           patient=patient,
                           doctors=doctors,
                           available_beds=available_beds)


# ====================== DISCHARGE PATIENT ======================
@patient_bp.route('/discharge/<int:patient_id>', methods=['POST'])
def discharge_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)

    bed_message = ""

    # Safe Bed Release
    if patient.bed:
        bed = patient.bed[0] if isinstance(patient.bed, list) else patient.bed
        if bed:
            bed_number = bed.bed_number
            bed.status = 'available'
            bed.patient_id = None
            bed_message = f" and released bed {bed_number}"

    # Status change
    patient.status = 'Treated'

    db.session.commit()

    # Activity Log
    activity = ActivityLog(
        activity_type="Patient Discharged",
        description=f"Patient {patient.name} treated successfully{bed_message}."
    )
    db.session.add(activity)
    db.session.commit()

    flash(f'Patient {patient.name} has been successfully treated{bed_message}.', 'success')
    return redirect(url_for('patient.list_patients'))