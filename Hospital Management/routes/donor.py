from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models.donor import Donor
from models.activity import ActivityLog
from datetime import datetime

donor_bp = Blueprint('donor', __name__, url_prefix='/admin/donor')


@donor_bp.before_request
@login_required
def restrict_to_admin():
    if current_user.role != 'admin':
        flash('Admin access only!', 'danger')
        return redirect(url_for('auth.login'))


# Donor List + Add Form
@donor_bp.route('/', methods=['GET', 'POST'])
def manage_donors():
    if request.method == 'POST':
        name = request.form.get('name')
        gender = request.form.get('gender')
        age = int(request.form.get('age'))
        blood_type = request.form.get('blood_type')
        phone = request.form.get('phone')
        email = request.form.get('email')
        address = request.form.get('address')
        last_donation_str = request.form.get('last_donation_date')

        last_donation_date = datetime.strptime(last_donation_str, '%Y-%m-%d').date() if last_donation_str else None

        new_donor = Donor(
            name=name,
            gender=gender,
            age=age,
            blood_type=blood_type,
            phone=phone,
            email=email,
            address=address,
            last_donation_date=last_donation_date,
            is_available=True
        )

        db.session.add(new_donor)
        db.session.commit()

        # Activity Log
        activity = ActivityLog(
            activity_type="Donor Added",
            description=f"New donor added: {name} ({blood_type})"
        )
        db.session.add(activity)
        db.session.commit()

        flash('Donor added successfully!', 'success')
        return redirect(url_for('donor.manage_donors'))

    donors = Donor.query.order_by(Donor.created_at.desc()).all()
    return render_template('admin_donor.html', donors=donors)


# Delete Donor
@donor_bp.route('/delete/<int:donor_id>', methods=['POST'])
def delete_donor(donor_id):
    donor = Donor.query.get_or_404(donor_id)

    activity = ActivityLog(
        activity_type="Donor Deleted",
        description=f"Donor deleted: {donor.name} ({donor.blood_type})"
    )
    db.session.add(activity)

    db.session.delete(donor)
    db.session.commit()

    flash(f'Donor {donor.name} has been deleted!', 'danger')
    return redirect(url_for('donor.manage_donors'))