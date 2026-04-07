from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db
from models.user import User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # Agar user already logged in hai toh uske role ke hisaab se redirect kar do
    if current_user.is_authenticated:
        return redirect_based_on_role(current_user)

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and user.password == password:  # Baad mein bcrypt use karenge
            login_user(user)
            flash(f'Welcome {user.full_name or user.username}!', 'success')
            return redirect_based_on_role(user)
        else:
            flash('Invalid username or password', 'danger')

    return render_template('login.html')


def redirect_based_on_role(user):
    """Role ke hisaab se sahi dashboard pe redirect karta hai"""
    if user.role == 'admin':
        return redirect(url_for('admin.dashboard'))

    elif user.role == 'receptionist':
        return redirect(url_for('receptionist.dashboard'))

    else:
        flash('Invalid role assigned to this user.', 'danger')
        return redirect(url_for('auth.login'))


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))