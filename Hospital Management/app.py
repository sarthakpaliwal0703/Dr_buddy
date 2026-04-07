from flask import Flask, redirect, url_for
from flask_login import current_user
from extensions import db, migrate, login_manager
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # ====================== ALL MODELS IMPORT ======================
    from models.user import User
    from models.patient import Patient
    from models.bloodbank import BloodBank
    from models.bed import Bed
    from models.donor import Donor
    from models.doctor import Doctor
    from models.activity import ActivityLog
    from models.appointment import Appointment
    from models.staff import Staff

    # User Loader for Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ====================== REGISTER ALL BLUEPRINTS ======================
    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.doctor import doctor_bp
    from routes.receptionist import receptionist_bp
    from routes.patient import patient_bp
    from routes.staff import staff_bp
    from routes.bed import bed_bp
    from routes.donor import donor_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(doctor_bp)
    app.register_blueprint(receptionist_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(bed_bp)
    app.register_blueprint(donor_bp)

    # Root Route - Auto redirect based on role
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            if current_user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif current_user.role == 'receptionist':
                return redirect(url_for('receptionist.dashboard'))
        return redirect(url_for('auth.login'))

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)