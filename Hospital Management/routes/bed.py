from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models.bed import Bed
from models.patient import Patient

bed_bp = Blueprint('bed', __name__, url_prefix='/admin/bed')

@bed_bp.before_request
@login_required
def restrict_to_admin():
    if current_user.role != 'admin':
        flash('Admin access only!', 'danger')
        return redirect(url_for('auth.login'))


@bed_bp.route('/')
def bed_list():
    beds = Bed.query.all()
    return render_template('admin_bed.html', beds=beds)


# Optional: Bed status manually change karne ke liye (future use)
@bed_bp.route('/toggle/<int:bed_id>')
def toggle_bed_status(bed_id):
    bed = Bed.query.get_or_404(bed_id)
    bed.status = 'occupied' if bed.status == 'available' else 'available'
    db.session.commit()
    flash(f'Bed {bed.bed_number} status changed!', 'info')
    return redirect(url_for('bed.bed_list'))