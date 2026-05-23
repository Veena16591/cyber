from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, abort, jsonify, session, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from sqlalchemy import or_, and_
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as RLImage
from reportlab.lib import colors
from datetime import datetime, timedelta
import os, json, uuid, io
from PIL import Image
from functools import wraps

# ══════════════════════════════════════════════════════════════════════════════
#  FLASK APP CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

app = Flask(__name__)
app.secret_key = 'cyber-crime-portal-2024-secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cybercrime.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# File Upload Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
EVIDENCE_FOLDER = os.path.join(UPLOAD_FOLDER, 'evidence')
CRIMINAL_PHOTOS_FOLDER = os.path.join(UPLOAD_FOLDER, 'criminal_photos')
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

os.makedirs(EVIDENCE_FOLDER, exist_ok=True)
os.makedirs(CRIMINAL_PHOTOS_FOLDER, exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Secure Access Required: Please log in or register to report an incident.'
login_manager.login_message_category = 'warning'

# ══════════════════════════════════════════════════════════════════════════════
#  DATABASE MODELS
# ══════════════════════════════════════════════════════════════════════════════

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(15))
    password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    complaints = db.relationship('Complaint', backref='complainant', lazy=True, cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)

class Admin(UserMixin, db.Model):
    __tablename__ = 'admins'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    notifications = db.relationship('Notification', backref='admin', lazy=True, cascade='all, delete-orphan', foreign_keys='Notification.admin_id')

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)
    
    def get_id(self):
        return f"admin_{self.id}"

# Association table for many-to-many relationship between Criminal and Case
criminal_cases = db.Table(
    'criminal_cases',
    db.Column('criminal_id', db.Integer, db.ForeignKey('criminals.id'), primary_key=True),
    db.Column('case_id', db.Integer, db.ForeignKey('cases.id'), primary_key=True)
)

class Criminal(db.Model):
    __tablename__ = 'criminals'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(15))
    address = db.Column(db.Text)
    crime_type = db.Column(db.String(100))
    status = db.Column(db.String(50), default='Active')
    dob = db.Column(db.Date)
    gender = db.Column(db.String(10))
    note = db.Column(db.Text)
    photo_filename = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    cases = db.relationship('Case', secondary=criminal_cases, backref='criminals', lazy=True)

class Case(db.Model):
    __tablename__ = 'cases'
    id = db.Column(db.Integer, primary_key=True)
    case_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    crime_type = db.Column(db.String(100))
    status = db.Column(db.String(50), default='Open')
    location = db.Column(db.String(255))
    officer_assigned = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

class Complaint(db.Model):
    __tablename__ = 'complaints'
    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.String(20), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    description = db.Column(db.Text)
    incident_date = db.Column(db.Date)
    evidence_url = db.Column(db.String(500))
    evidence_filename = db.Column(db.String(255))
    crime_type = db.Column(db.String(100))
    location = db.Column(db.String(255))
    ai_confidence = db.Column(db.Float, default=0)
    priority = db.Column(db.String(20), default='Low')
    sentiment = db.Column(db.String(50), default='neutral')
    status = db.Column(db.String(50), default='Open')
    admin_notes = db.Column(db.Text)
    filed_date = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(50))  # 'case_filed', 'case_updated', 'message'
    title = db.Column(db.String(255))
    message = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('admins.id'), nullable=True)
    case_id = db.Column(db.String(20))
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

# ═══════════════════════════════════════════════════════════════════════════════
#  LOGIN MANAGER
# ═══════════════════════════════════════════════════════════════════════════════

@login_manager.user_loader
def load_user(user_id):
    if user_id.startswith('admin_'):
        return Admin.query.get(int(user_id.split('_')[1]))
    return User.query.get(int(user_id))

# ══════════════════════════════════════════════════════════════════════════════
#  UTILITY FUNCTIONS
# ══════════════════════════════════════════════════════════════════════════════

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def hash_password(password):
    return generate_password_hash(password)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not isinstance(current_user, Admin):
            flash('Access denied. Admin login required.', 'error')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

def generate_case_id():
    latest = Complaint.query.order_by(Complaint.id.desc()).first()
    if not latest:
        return 'CC-2024-1001'
    num = int(latest.case_id.split('-')[-1]) + 1
    return f'CC-2024-{num}'

def create_notification(type_val, title, message, case_id=None, user_id=None, admin_id=None):
    notif = Notification(
        type=type_val,
        title=title,
        message=message,
        case_id=case_id,
        user_id=user_id,
        admin_id=admin_id
    )
    db.session.add(notif)
    db.session.commit()

def generate_complaint_pdf(complaint):
    """Generate PDF for a complaint"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Header
    story.append(Paragraph("CYBER CRIME COMPLAINT REPORT", styles['Title']))
    story.append(Spacer(1, 0.3 * inch))

    # Case Details Table
    case_data = [
        ['Case ID:', complaint.case_id or 'N/A'],
        ['Filed Date:', complaint.filed_date.strftime('%Y-%m-%d %H:%M:%S') if complaint.filed_date else 'N/A'],
        ['Status:', (complaint.status or 'Open').upper()],
        ['Priority:', complaint.priority or 'Low'],
        ['Crime Type:', complaint.crime_type or 'Not Classified'],
        ['Emotion/Sentiment:', complaint.sentiment or 'Neutral'],
        ['AI Confidence:', f"{(complaint.ai_confidence or 0):.1f}%"],
        ['Location:', complaint.location or 'Not Provided'],
        ['Description:', complaint.description or 'No description'],
    ]
    case_table = Table(case_data, colWidths=[2*inch, 4*inch])
    case_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(case_table)
    story.append(Spacer(1, 0.3 * inch))

    # Complainant Info
    story.append(Paragraph("<b>Complainant Information</b>", styles['Heading2']))
    complainant_data = [
        ['Name:', getattr(complaint.complainant, 'name', 'N/A')],
        ['Email:', getattr(complaint.complainant, 'email', 'N/A')],
        ['Phone:', getattr(complaint.complainant, 'phone', 'N/A')],
    ]
    complainant_table = Table(complainant_data, colWidths=[2*inch, 4*inch])
    complainant_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(complainant_table)
    story.append(Spacer(1, 0.3 * inch))

    # Complaint Details
    story.append(Paragraph("<b>Incident Details</b>", styles['Heading2']))
    story.append(Spacer(1, 0.15 * inch))
    if complaint.location:
        story.append(Paragraph(f"<b>Location:</b> {complaint.location}", styles['Normal']))
    if complaint.incident_date:
        story.append(Paragraph(f"<b>Incident Date:</b> {complaint.incident_date.strftime('%Y-%m-%d')}", styles['Normal']))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph(f"<b>Description:</b>", styles['Normal']))
    story.append(Paragraph(complaint.description or 'No description provided', styles['Normal']))

    doc.build(story)
    buffer.seek(0)
    return buffer

# ══════════════════════════════════════════════════════════════════════════════
#  PUBLIC ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@app.route('/')
def index():
    total_complaints = Complaint.query.count()
    resolved_cases = Complaint.query.filter_by(status='Resolved').count()
    # Add some base 'historical' numbers if database is empty for demo purposes
    stats = {
        'total': total_complaints if total_complaints > 0 else 0,
        'resolved': resolved_cases if resolved_cases > 0 else 0
    }
    return render_template('home.html', stats=stats)

@app.route('/about')
def about():
    total_complaints = Complaint.query.count()
    resolved_cases = Complaint.query.filter_by(status='Resolved').count()
    stats = {
        'total': total_complaints if total_complaints > 0 else 0,
        'resolved': resolved_cases if resolved_cases > 0 else 0
    }
    return render_template('about_us.html', stats=stats)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        flash('Thank you for contacting us. We will respond shortly.', 'success')
        return redirect(url_for('index'))
    return render_template('contact.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not all([name, email, password, confirm_password]):
            flash('All fields are required.', 'error')
            return redirect(url_for('register'))

        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return redirect(url_for('register'))

        user = User(name=name, email=email, phone=phone)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            flash(f'Welcome, {user.name}!', 'success')
            return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid email or password.', 'error')

    return render_template('login.html')

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        user = User.query.filter_by(email=email).first()
        if user:
            # In a real application, send an email here.
            flash('A password reset link has been sent to your email.', 'success')
        else:
            flash('If the email is registered, a password reset link has been sent.', 'success')
        return redirect(url_for('login'))
    return render_template('forgot_password.html')
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('index'))

@app.route('/track', methods=['GET'])
def track():
    case_id = request.args.get('case_id', '').strip()
    complaint = None
    if case_id:
        complaint = Complaint.query.filter_by(case_id=case_id).first()
        if not complaint:
            flash('Case not found. Please check the Case ID.', 'warning')
    return render_template('track.html', complaint=complaint, case_id=case_id)

# ══════════════════════════════════════════════════════════════════════════════
#  USER DASHBOARD ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@app.route('/dashboard')
@login_required
def user_dashboard():
    if isinstance(current_user, Admin):
        return redirect(url_for('admin_dashboard'))
    
    user_id = int(current_user.get_id())
    complaints = Complaint.query.filter(Complaint.user_id == user_id).order_by(Complaint.filed_date.desc()).all()
    owned_case_ids = [c.case_id for c in complaints]

    # More robust notification fetching
    notifications_query = Notification.query.filter(
        or_(
            Notification.user_id == user_id,
            and_(Notification.user_id == None, Notification.case_id.in_(owned_case_ids))
        )
    ).order_by(Notification.created_at.desc())

    # Fetch all for counting unread, but only 5 for display
    all_notifs = notifications_query.all()
    recent_notifications = all_notifs[:5]
    unread_notifications = sum(1 for n in all_notifs if not n.is_read)

    stats = {
        'total': len(complaints),
        'open': sum(1 for c in complaints if c.status == 'Open'),
        'resolved': sum(1 for c in complaints if c.status == 'Resolved'),
    }
    return render_template(
        'user_dashboard.html',
        complaints=complaints,
        notifications=recent_notifications,
        stats=stats,
        unread_notifications=unread_notifications
    )

@app.route('/api/predict-crime', methods=['POST'])
@login_required
def predict_crime():
    from ml_model.classifier import classify_complaint
    data = request.get_json() or {}
    description = data.get('description', '')
    if not description or len(description.strip()) < 10:
        return jsonify({'error': 'Description too short'}), 400

    result = classify_complaint(description)
    return jsonify({
        'crime_type': result.get('crime_type', 'Unknown'),
        'confidence': round(result.get('confidence', 0), 1),
        'sentiment': result.get('sentiment', 'neutral'),
        'priority': result.get('priority', 'Low')
    })

@app.route('/file-complaint', methods=['GET', 'POST'])
@login_required
def file_complaint():
    if isinstance(current_user, Admin):
        return redirect(url_for('admin_dashboard'))
    
    if request.method == 'POST':
        description = request.form.get('description', '').strip()
        crime_type = request.form.get('crime_type', '').strip()
        location = request.form.get('location', '').strip()
        incident_date_str = request.form.get('incident_date', '').strip()
        ai_confidence = request.form.get('ai_confidence', '')
        sentiment = request.form.get('sentiment', 'neutral').strip()
        priority = request.form.get('priority', 'Low').strip()

        if not all([description, location, incident_date_str]):
            flash('Please fill in all required fields.', 'danger')
            return redirect(url_for('file_complaint'))

        try:
            incident_date = datetime.strptime(incident_date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid date format.', 'danger')
            return redirect(url_for('file_complaint'))

        if ai_confidence:
            try:
                ai_confidence = float(ai_confidence)
            except ValueError:
                ai_confidence = 0.0
        else:
            ai_confidence = 0.0

        if not crime_type:
            from ml_model.classifier import classify_complaint
            result = classify_complaint(description)
            crime_type = result.get('crime_type', 'Other')
            ai_confidence = round(result.get('confidence', 0), 1)
            sentiment = result.get('sentiment', 'neutral')
            priority = result.get('priority', 'Low')

        # Evidence is mandatory
        if 'evidence' not in request.files or not request.files['evidence'].filename:
            flash('Evidence file is mandatory for filing complaints.', 'danger')
            return redirect(url_for('file_complaint'))

        file = request.files['evidence']
        if not file or not file.filename or not allowed_file(file.filename):
            flash('Invalid file type. Allowed: PDF, PNG, JPG, JPEG, GIF, DOC, DOCX', 'danger')
            return redirect(url_for('file_complaint'))

        ext = secure_filename(file.filename).rsplit('.', 1)[1].lower()
        filename = f"evidence_{uuid.uuid4().hex}.{ext}"
        file.save(os.path.join(EVIDENCE_FOLDER, filename))

        case_id = generate_case_id()
        complaint = Complaint(
            case_id=case_id,
            user_id=current_user.id,
            description=description,
            crime_type=crime_type,
            location=location,
            incident_date=incident_date,
            evidence_filename=filename,
            ai_confidence=ai_confidence,
            sentiment=sentiment,
            priority=priority,
            status='Open'
        )
        db.session.add(complaint)
        db.session.commit()

        # Notify admins
        for admin in Admin.query.all():
            create_notification(
                'case_filed',
                'New Complaint Filed',
                f'New complaint filed by {current_user.name} - Case: {case_id}',
                case_id=case_id,
                admin_id=admin.id
            )

        # Notify user
        notif_user = Notification(
            type='case_filed',
            title='Complaint Filed',
            message=f'Your complaint {case_id} has been filed successfully.',
            case_id=case_id,
            user_id=current_user.id
        )
        db.session.add(notif_user)

        # Notify all Admins
        admins = Admin.query.all()
        for admin in admins:
            notif_admin = Notification(
                type='case_filed',
                title='New Report Filed',
                message=f'New complaint {case_id} received from {current_user.name}.',
                case_id=case_id,
                admin_id=admin.id
            )
            db.session.add(notif_admin)

        db.session.commit()

        flash(f'Complaint filed successfully! Your Case ID: {case_id}', 'success')
        return redirect(url_for('view_complaint', case_id=case_id))

    return render_template('file_complaint.html')

@app.route('/complaint/<case_id>')
@login_required
def view_complaint(case_id):
    if isinstance(current_user, Admin):
        complaint = Complaint.query.filter_by(case_id=case_id).first_or_404()
    else:
        complaint = Complaint.query.filter_by(case_id=case_id, user_id=current_user.id).first_or_404()
    return render_template('complaint_detail.html', complaint=complaint)

@app.route('/complaint/<case_id>/pdf')
@login_required
def download_complaint_pdf(case_id):
    complaint = Complaint.query.filter_by(case_id=case_id).first_or_404()
    if complaint.user_id != current_user.id and not isinstance(current_user, Admin):
        abort(403)

    pdf_buffer = generate_complaint_pdf(complaint)
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f'{case_id}_report.pdf',
        mimetype='application/pdf'
    )

@app.route('/admin/complaint/<case_id>/pdf')
@login_required
@admin_required
def admin_download_complaint_pdf(case_id):
    complaint = Complaint.query.filter_by(case_id=case_id).first_or_404()
    pdf_buffer = generate_complaint_pdf(complaint)
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f'case_{case_id}.pdf',
        mimetype='application/pdf'
    )

@app.route('/notifications')
@login_required
def notifications():
    if isinstance(current_user, Admin):
        notifs = Notification.query.filter(Notification.admin_id == current_user.id).order_by(Notification.created_at.desc()).all()
    else:
        user_id = int(current_user.get_id())
        complaints = Complaint.query.filter(Complaint.user_id == user_id).all()
        owned_case_ids = [c.case_id for c in complaints]

        notifs = Notification.query.filter(
            or_(
                Notification.user_id == user_id,
                and_(Notification.user_id == None, Notification.case_id.in_(owned_case_ids))
            )
        ).order_by(Notification.created_at.desc()).all()
    for n in notifs:
        if not n.is_read:
            n.is_read = True
    db.session.commit()
    return render_template('notifications.html', notifications=notifs)

@app.route('/notification/<int:notif_id>/mark-read', methods=['POST'])
@login_required
def mark_notification_read(notif_id):
    notif = Notification.query.get_or_404(notif_id)
    if notif.user_id != current_user.id and notif.admin_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    notif.is_read = True
    db.session.commit()
    return jsonify({'success': True})

# ══════════════════════════════════════════════════════════════════════════════
#  ADMIN ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@app.route('/admin/register', methods=['GET', 'POST'])
def admin_register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        admin_key = request.form.get('admin_key', '')

        if admin_key != 'ADMIN2024':
            flash('Invalid admin registration key.', 'error')
            return redirect(url_for('admin_register'))

        if Admin.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return redirect(url_for('admin_register'))

        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('admin_register'))

        admin = Admin(name=name, email=email)
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        flash('Admin registration successful! Please log in.', 'success')
        return redirect(url_for('admin_login'))

    return render_template('admin_register.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        admin = Admin.query.filter_by(email=email).first()
        if admin and admin.check_password(password):
            login_user(admin)
            flash(f'Welcome, {admin.name}!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid email or password.', 'error')

    return render_template('admin_login.html')

@app.route('/admin/forgot-password', methods=['GET', 'POST'])
def admin_forgot_password():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        admin = Admin.query.filter_by(email=email).first()
        if admin:
            flash('A secure password reset protocol has been initiated for this official email.', 'info')
        else:
            flash('If the email is registered in the official database, a reset protocol has been initiated.', 'info')
        return redirect(url_for('admin_login'))
    return render_template('admin_forgot_password.html')

@app.route('/admin/reset-password', methods=['GET', 'POST'])
def admin_reset_password():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        new_password = request.form.get('password', '')
        admin = Admin.query.filter_by(email=email).first()
        if admin:
            admin.set_password(new_password)
            db.session.commit()
            flash('Password reset successful. Please log in with your new official credentials.', 'success')
            return redirect(url_for('admin_login'))
        flash('Invalid email address.', 'error')
    return render_template('admin_reset_password.html')

@app.route('/admin/logout')
@login_required
@admin_required
def admin_logout():
    logout_user()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('admin_login'))

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    complaints = Complaint.query.order_by(Complaint.filed_date.desc()).all()
    criminals = Criminal.query.all()
    notifications = Notification.query.filter_by(admin_id=current_user.id).order_by(Notification.created_at.desc()).limit(5).all()
    
    stats = {
        'total_complaints': len(complaints),
        'open': sum(1 for c in complaints if c.status == 'Open'),
        'resolved': sum(1 for c in complaints if c.status == 'Resolved'),
        'in_review': sum(1 for c in complaints if c.status == 'In Review'),
        'total_criminals': len(criminals),
        'high_priority': sum(1 for c in complaints if c.priority == 'High'),
    }

    # Crime type distribution
    crime_types = {}
    for complaint in complaints:
        crime_types[complaint.crime_type] = crime_types.get(complaint.crime_type, 0) + 1

    return render_template('admin_dashboard.html', 
                           complaints=complaints, 
                           criminals=criminals,
                           notifications=notifications,
                           stats=stats,
                           crime_types=json.dumps(crime_types))

@app.route('/admin/complaints')
@login_required
@admin_required
def admin_complaints():
    status_filter = request.args.get('status', 'all')
    priority_filter = request.args.get('priority', '')
    page = request.args.get('page', 1, type=int)
    
    query = Complaint.query.order_by(Complaint.filed_date.desc())
    if status_filter != 'all':
        if status_filter == 'High':
            query = query.filter_by(priority='High')
        else:
            query = query.filter_by(status=status_filter)
    if priority_filter:
        query = query.filter_by(priority=priority_filter)
    
    complaints = query.paginate(page=page, per_page=10)
    return render_template('admin_cases_list.html', complaints=complaints, filter=status_filter)

@app.route('/admin/complaint/<case_id>')
@login_required
@admin_required
def admin_view_complaint(case_id):
    complaint = Complaint.query.filter_by(case_id=case_id).first_or_404()
    return render_template('admin_case_detail.html', complaint=complaint)

@app.route('/admin/complaint/<case_id>/update', methods=['POST'])
@login_required
@admin_required
def admin_update_complaint(case_id):
    complaint = Complaint.query.filter_by(case_id=case_id).first_or_404()

    old_status = complaint.status
    old_priority = complaint.priority
    old_notes = complaint.admin_notes or ""

    new_status = request.form.get('status', old_status)
    new_priority = request.form.get('priority', old_priority)
    new_notes = request.form.get('admin_notes', "").strip()

    # Update complaint
    complaint.status = new_status
    complaint.priority = new_priority
    complaint.admin_notes = new_notes
    complaint.updated_at = datetime.now()
    db.session.commit()

    # Determine what changed for the notification
    changes = []
    if new_status != old_status:
        changes.append(f"Status changed to {new_status}")
    if new_priority != old_priority:
        changes.append(f"Priority set to {new_priority}")
    if new_notes != old_notes:
        changes.append("Investigator notes updated")

    # Always notify the user if they exist and any field was touched
    if complaint.user_id:
        final_title = "Case Update"
        if len(changes) == 1:
            final_title = changes[0]
        elif not changes:
            # Fallback if admin clicked save without changing specific fields we track
            final_title = "Case Record Updated"
            changes = ["General updates made to your case record"]

        final_message = f"Update for Case {complaint.case_id}: " + "; ".join(changes) + "."
        
        # Create the notification record
        notif = Notification(
            type='case_updated',
            title=final_title,
            message=final_message,
            case_id=complaint.case_id,
            user_id=complaint.user_id, # Link directly to the user
            admin_id=None # Ensure it's not flagged as an admin notification
        )
        db.session.add(notif)
        db.session.commit()

    flash('Case updated and user notified successfully.', 'success')
    return redirect(url_for('admin_view_complaint', case_id=case_id))

@app.route('/admin/reports')
@login_required
@admin_required
def admin_reports():
    complaints = Complaint.query.all()
    criminals = Criminal.query.all()
    return render_template('admin_reports.html', complaints=complaints, criminals=criminals)

# ══════════════════════════════════════════════════════════════════════════════
#  CRIMINAL MANAGEMENT ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@app.route('/admin/criminals')
@login_required
@admin_required
def admin_criminals():
    page = request.args.get('page', 1, type=int)
    criminals = Criminal.query.order_by(Criminal.created_at.desc()).paginate(page=page, per_page=10)
    return render_template('admin_criminals.html', criminals=criminals)

@app.route('/admin/criminal/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_criminal():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        phone_number = request.form.get('phone_number', '').strip()
        address = request.form.get('address', '').strip()
        crime_type = request.form.get('crime_type', '').strip()
        status = request.form.get('status', 'Active')
        gender = request.form.get('gender', '')
        dob_str = request.form.get('dob', '')
        note = request.form.get('note', '')

        if not all([name, phone_number, address, crime_type]):
            flash('All required fields must be filled.', 'error')
            return redirect(url_for('add_criminal'))

        photo_filename = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename:
                if allowed_file(file.filename):
                    ext = secure_filename(file.filename).rsplit('.', 1)[1].lower()
                    filename = f"criminal_{uuid.uuid4().hex}.{ext}"
                    filepath = os.path.join(CRIMINAL_PHOTOS_FOLDER, filename)
                    
                    # Optimize image
                    img = Image.open(file)
                    img.thumbnail((400, 400))
                    img.save(filepath)
                    photo_filename = filename
                else:
                    flash('Invalid photo format. Allowed: PNG, JPG, JPEG, GIF', 'error')
                    return redirect(url_for('add_criminal'))

        try:
            dob = datetime.strptime(dob_str, '%Y-%m-%d').date() if dob_str else None
        except:
            dob = None

        criminal = Criminal(
            name=name,
            phone_number=phone_number,
            address=address,
            crime_type=crime_type,
            status=status,
            gender=gender,
            dob=dob,
            note=note,
            photo_filename=photo_filename
        )
        db.session.add(criminal)
        db.session.commit()

        flash('Criminal record added successfully.', 'success')
        return redirect(url_for('admin_criminals'))

    return render_template('add_criminal.html')

@app.route('/admin/criminal/<int:criminal_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_criminal(criminal_id):
    criminal = Criminal.query.get_or_404(criminal_id)

    if request.method == 'POST':
        criminal.name = request.form.get('name', '').strip()
        criminal.phone_number = request.form.get('phone_number', '').strip()
        criminal.address = request.form.get('address', '').strip()
        criminal.crime_type = request.form.get('crime_type', '').strip()
        criminal.status = request.form.get('status', 'Active')
        criminal.gender = request.form.get('gender', '')
        criminal.note = request.form.get('note', '')

        dob_str = request.form.get('dob', '')
        try:
            criminal.dob = datetime.strptime(dob_str, '%Y-%m-%d').date() if dob_str else None
        except:
            pass

        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename and allowed_file(file.filename):
                ext = secure_filename(file.filename).rsplit('.', 1)[1].lower()
                filename = f"criminal_{uuid.uuid4().hex}.{ext}"
                filepath = os.path.join(CRIMINAL_PHOTOS_FOLDER, filename)
                img = Image.open(file)
                img.thumbnail((400, 400))
                img.save(filepath)
                criminal.photo_filename = filename

        criminal.updated_at = datetime.now()
        db.session.commit()
        flash('Criminal record updated successfully.', 'success')
        return redirect(url_for('admin_criminals'))

    return render_template('edit_criminal.html', criminal=criminal)

@app.route('/admin/criminal/<int:criminal_id>')
@login_required
@admin_required
def view_criminal(criminal_id):
    criminal = Criminal.query.get_or_404(criminal_id)
    return render_template('criminal_detail.html', criminal=criminal)

@app.route('/admin/criminal/<int:criminal_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_criminal(criminal_id):
    criminal = Criminal.query.get_or_404(criminal_id)
    db.session.delete(criminal)
    db.session.commit()
    flash('Criminal record deleted.', 'success')
    return redirect(url_for('admin_criminals'))

# ══════════════════════════════════════════════════════════════════════════════
#  FILE SERVING ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@app.route('/uploads/evidence/<filename>')
def serve_evidence(filename):
    safe = secure_filename(filename)
    try:
        return send_from_directory(EVIDENCE_FOLDER, safe)
    except:
        abort(404)

@app.route('/uploads/criminal-photos/<filename>')
def serve_criminal_photo(filename):
    safe = secure_filename(filename)
    try:
        return send_from_directory(CRIMINAL_PHOTOS_FOLDER, safe)
    except:
        abort(404)

# ══════════════════════════════════════════════════════════════════════════════
#  ERROR HANDLERS
# ══════════════════════════════════════════════════════════════════════════════

@app.errorhandler(404)
def not_found(e):
    return render_template('error.html', error='Page not found'), 404

@app.errorhandler(403)
def forbidden(e):
    return render_template('error.html', error='Access denied'), 403

@app.errorhandler(500)
def server_error(e):
    return render_template('error.html', error='Server error'), 500

# ══════════════════════════════════════════════════════════════════════════════
#  CLI COMMANDS FOR SETUP
# ══════════════════════════════════════════════════════════════════════════════

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Admin': Admin, 'Criminal': Criminal, 'Complaint': Complaint}

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)