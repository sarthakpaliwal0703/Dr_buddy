from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models.user import User
from models.bloodbank import BloodBank
from models.bed import Bed
from models.donor import Donor
from models.activity import ActivityLog
from models.doctor import Doctor
from models.staff import Staff

admin_bp = Blueprint('admin', __name__)


@admin_bp.before_request
@login_required
def restrict_to_admin():
    if current_user.role != 'admin':
        flash('Admin access only.', 'danger')
        return redirect(url_for('auth.login'))


# ====================== DASHBOARD ======================
@admin_bp.route('/dashboard')
def dashboard():
    # Updated Statistics
    staff_count = Staff.query.count()
    blood_total = db.session.query(db.func.sum(BloodBank.units_available)).scalar() or 0
    beds_available = Bed.query.filter_by(status='available').count()
    donors_available = Donor.query.filter_by(is_available=True).count()

    # Recent Activities (Latest 8)
    activities = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(8).all()

    return render_template('admin_dashboard.html',
                           staff_count=staff_count,
                           blood_total=blood_total,
                           beds_available=beds_available,
                           donors_available=donors_available,
                           activities=activities)


# ====================== STAFF ======================
@admin_bp.route('/staff')
def staff():
    staff_list = Staff.query.order_by(Staff.join_date.desc()).all()
    return render_template('admin_staff.html', staff_list=staff_list)


# ====================== BLOOD BANK ======================
@admin_bp.route('/blood')
def blood():
    blood_list = BloodBank.query.all()
    return render_template('admin_blood.html', blood_list=blood_list)


@admin_bp.route('/blood/add', methods=['POST'])
def blood_add():
    blood_type = request.form['blood_type']
    units = int(request.form.get('units', 0))

    existing = BloodBank.query.filter_by(blood_type=blood_type).first()
    if existing:
        existing.units_available += units
    else:
        new_entry = BloodBank(blood_type=blood_type, units_available=units)
        db.session.add(new_entry)

    db.session.commit()

    # Log Activity
    activity = ActivityLog(
        activity_type="Blood Stock Updated",
        description=f"{units} units of {blood_type} blood added/updated"
    )
    db.session.add(activity)
    db.session.commit()

    flash('Blood stock updated successfully', 'success')
    return redirect(url_for('admin.blood'))


# ====================== BED MANAGEMENT ======================
@admin_bp.route('/bed')
def bed():
    beds = Bed.query.all()
    return render_template('admin_bed.html', beds=beds)


# ====================== DONOR ======================
@admin_bp.route('/donor')
def donor():
    donors = Donor.query.all()
    return render_template('admin_donor.html', donors=donors)


# ====================== DOCTOR MANAGEMENT ======================
@admin_bp.route('/doctors')
def doctors():
    doctors_list = Doctor.query.all()
    return render_template('admin_doctor.html', doctors_list=doctors_list)


# ====================== ACTIVITY LOG - VIEW ALL ======================
@admin_bp.route('/activity-log')
def activity_log():
    # Search functionality
    search_query = request.args.get('search', '').strip()

    query = ActivityLog.query

    if search_query:
        query = query.filter(
            db.or_(
                ActivityLog.activity_type.ilike(f'%{search_query}%'),
                ActivityLog.description.ilike(f'%{search_query}%')
            )
        )

    # Get all activities sorted by latest first
    activities = query.order_by(ActivityLog.timestamp.desc()).all()

    return render_template('admin_viewlist.html',
                           activities=activities,
                           search=search_query)

