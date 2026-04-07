from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models.staff import Staff
from models.activity import ActivityLog
from datetime import datetime

staff_bp = Blueprint('staff', __name__, url_prefix='/admin/staff')

@staff_bp.before_request
@login_required
def restrict_to_admin():
    if current_user.role != 'admin':
        flash('Admin access only!', 'danger')
        return redirect(url_for('auth.login'))


# Staff List + Add Form
@staff_bp.route('/', methods=['GET', 'POST'])
def manage_staff():
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            designation = request.form.get('designation')
            gender = request.form.get('gender')
            phone = request.form.get('phone')
            email = request.form.get('email')
            salary = float(request.form.get('salary'))
            shift = request.form.get('shift')
            join_date_str = request.form.get('join_date')

            join_date = datetime.strptime(join_date_str, '%Y-%m-%d').date()

            new_staff = Staff(
                name=name,
                designation=designation,
                gender=gender,
                phone=phone,
                email=email,
                salary=salary,
                shift=shift,
                join_date=join_date,
                status='Active'
            )

            db.session.add(new_staff)
            db.session.commit()

            # Activity Log
            activity = ActivityLog(
                activity_type="Staff Added",
                description=f"New staff added: {name} as {designation}"
            )
            db.session.add(activity)
            db.session.commit()

            flash('Staff member added successfully!', 'success')
            return redirect(url_for('staff.manage_staff'))

        except Exception as e:
            db.session.rollback()
            flash(f'Error adding staff: {str(e)}', 'danger')
            return redirect(url_for('staff.manage_staff'))

    staff_list = Staff.query.all()
    return render_template('admin_staff.html', staff_list=staff_list)


# Delete Staff
@staff_bp.route('/delete/<int:staff_id>', methods=['POST'])
def delete_staff(staff_id):
    staff = Staff.query.get_or_404(staff_id)

    activity = ActivityLog(
        activity_type="Staff Deleted",
        description=f"Staff deleted: {staff.name} ({staff.designation})"
    )
    db.session.add(activity)

    db.session.delete(staff)
    db.session.commit()

    flash(f'Staff member {staff.name} has been deleted!', 'danger')
    return redirect(url_for('staff.manage_staff'))