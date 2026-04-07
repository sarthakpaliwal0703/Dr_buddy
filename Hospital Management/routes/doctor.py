from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models.doctor import Doctor
from models.activity import ActivityLog
from werkzeug.utils import secure_filename
import os

doctor_bp = Blueprint('doctor', __name__, url_prefix='/admin/doctors')

@doctor_bp.before_request
@login_required
def restrict_to_admin():
    if current_user.role != 'admin':
        flash('Admin access only!', 'danger')
        return redirect(url_for('auth.login'))


# ====================== LIST + ADD DOCTOR ======================
@doctor_bp.route('/', methods=['GET', 'POST'])
def manage_doctors():
    if request.method == 'POST':
        name = request.form.get('name')
        specialty = request.form.get('specialty')
        experience = request.form.get('experience')
        phone = request.form.get('phone')
        email = request.form.get('email')
        salary = request.form.get('salary')

        image_file = request.files.get('image')
        image_filename = None

        if image_file and image_file.filename:
            image_filename = secure_filename(image_file.filename)
            upload_folder = os.path.join('static', 'uploads', 'doctors')
            os.makedirs(upload_folder, exist_ok=True)
            image_file.save(os.path.join(upload_folder, image_filename))

        new_doctor = Doctor(
            name=name,
            image=image_filename,
            specialty=specialty,
            experience=int(experience),
            phone=phone,
            email=email,
            salary=float(salary)
        )

        db.session.add(new_doctor)
        db.session.commit()

        # Activity Log
        activity = ActivityLog(
            activity_type="Doctor Added",
            description=f"Dr. {name} ({specialty}) added with {experience} years experience"
        )
        db.session.add(activity)
        db.session.commit()

        flash('Doctor added successfully!', 'success')
        return redirect(url_for('doctor.manage_doctors'))

    doctors = Doctor.query.all()
    return render_template('admin_doctor.html', doctors=doctors)


# ====================== EDIT DOCTOR ======================
@doctor_bp.route('/edit/<int:doctor_id>', methods=['GET', 'POST'])
def edit_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)

    if request.method == 'POST':
        doctor.name = request.form.get('name')
        doctor.specialty = request.form.get('specialty')
        doctor.experience = int(request.form.get('experience'))
        doctor.phone = request.form.get('phone')
        doctor.email = request.form.get('email')
        doctor.salary = float(request.form.get('salary'))

        # Image update (optional)
        image_file = request.files.get('image')
        if image_file and image_file.filename:
            image_filename = secure_filename(image_file.filename)
            upload_folder = os.path.join('static', 'uploads', 'doctors')
            os.makedirs(upload_folder, exist_ok=True)
            image_file.save(os.path.join(upload_folder, image_filename))
            doctor.image = image_filename

        db.session.commit()

        # Activity Log for Edit
        activity = ActivityLog(
            activity_type="Doctor Updated",
            description=f"Dr. {doctor.name} ({doctor.specialty}) details updated"
        )
        db.session.add(activity)
        db.session.commit()

        flash('Doctor details updated successfully!', 'success')
        return redirect(url_for('doctor.manage_doctors'))

    # GET request - Show edit form
    return render_template('admin_doctor_edit.html', doctor=doctor)


# ====================== DELETE DOCTOR ======================
@doctor_bp.route('/delete/<int:doctor_id>', methods=['POST'])
def delete_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)

    activity = ActivityLog(
        activity_type="Doctor Deleted",
        description=f"Dr. {doctor.name} ({doctor.specialty}) was deleted"
    )
    db.session.add(activity)

    db.session.delete(doctor)
    db.session.commit()

    flash(f'Doctor {doctor.name} has been deleted!', 'danger')
    return redirect(url_for('doctor.manage_doctors'))