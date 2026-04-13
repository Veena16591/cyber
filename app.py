from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message
from werkzeug.utils import secure_filename
import re, hashlib, os, pickle, secrets
from datetime import datetime, date, timedelta
from ml_model.classifier import predict_complaint

app = Flask(__name__)

# ── SQLite Config ───────────────────────────────────────────────────────────────
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cybercrime_db.sqlite'
app.config['SECRET_KEY'] = 'cybershield_secret_2024'

# ── Mail Config ─────────────────────────────────────────────────────────────────
app.config['MAIL_SERVER']   = 'smtp.gmail.com'
app.config['MAIL_PORT']     = 587
app.config['MAIL_USE_TLS']  = True
app.config['MAIL_USERNAME'] = 'desaiveena660@gmail.com'
app.config['MAIL_PASSWORD'] = 'Tarun@2604'

# ── File Upload Config ─────────────────────────────────────────────────────────
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Create uploads folder if it doesn't exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

db = SQLAlchemy(app)
mail = Mail(app)

# ── Password Reset Token Storage ────────────────────────────────────────────────
reset_tokens = {}  # Format: {'token': {'email': 'user@example.com', 'type': 'user', 'expires': datetime}}

# ═══════════════════════════════════════════════════════════════════════════════
#  DATABASE MODELS
# ═══════════════════════════════════════════════════════════════════════════════
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    password = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'email': self.email, 'phone': self.phone}

class Admin(db.Model):
    __tablename__ = 'admins'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'email': self.email}

class Complaint(db.Model):
    __tablename__ = 'complaints'
    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.String(50), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    description = db.Column(db.Text, nullable=False)
    incident_date = db.Column(db.Date, nullable=False)
    evidence_url = db.Column(db.String(500))
    crime_type = db.Column(db.String(100), nullable=False)
    ai_confidence = db.Column(db.Float, default=0)
    priority = db.Column(db.String(20), default='Low')
    sentiment = db.Column(db.String(50), default='neutral')
    status = db.Column(db.String(30), default='Open')
    admin_notes = db.Column(db.Text)
    filed_date = db.Column(db.DateTime, default=datetime.utcnow)
    updated_date = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'case_id': self.case_id,
            'user_id': self.user_id,
            'description': self.description,
            'incident_date': self.incident_date,
            'evidence_url': self.evidence_url,
            'crime_type': self.crime_type,
            'ai_confidence': self.ai_confidence,
            'priority': self.priority,
            'sentiment': self.sentiment,
            'status': self.status,
            'admin_notes': self.admin_notes,
            'filed_date': self.filed_date,
            'updated_date': self.updated_date
        }

# ═══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════════════════════════
def init_db():
    """Initialize database with tables and sample data"""
    with app.app_context():
        db.create_all()
        
        # Add sample admin if not exists
        if Admin.query.filter_by(email='admin@cybercrime.gov').first() is None:
            admin_pwd = hash_password('Admin@123')
            admin = Admin(name='Administrator', email='admin@cybercrime.gov', password=admin_pwd)
            db.session.add(admin)
            db.session.commit()
            print("✓ Sample admin created: admin@cybercrime.gov / Admin@123")
        
        # Add sample user if not exists
        if User.query.filter_by(email='user@example.com').first() is None:
            user_pwd = hash_password('user123')
            user = User(name='Test User', email='user@example.com', phone='9876543210', password=user_pwd)
            db.session.add(user)
            db.session.commit()
            print("✓ Sample user created: user@example.com / user123")

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def send_email(to, subject, body):
    try:
        msg = Message(subject, sender=app.config['MAIL_USERNAME'], recipients=[to])
        msg.body = body
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Mail error: {e}")
        return False

def generate_case_id():
    try:
        count = Complaint.query.count()
        return f"CC-{1000 + count + 1}"
    except Exception:
        import time
        return f"CC-{int(time.time())}"

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_upload_file(file):
    """Save uploaded file and return file path"""
    try:
        if file and file.filename and allowed_file(file.filename):
            # Create secure filename with timestamp to avoid conflicts
            ext = file.filename.rsplit('.', 1)[1].lower()
            filename = f"evidence_{secrets.token_hex(8)}_{datetime.utcnow().timestamp()}.{ext}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            return filepath
        else:
            return None
    except Exception as e:
        print(f"File save error: {e}")
        return None

# ═══════════════════════════════════════════════════════════════════════════════
#  HOME
# ═══════════════════════════════════════════════════════════════════════════════
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about-us')
def about():
    return render_template('about_us.html')

@app.route('/contact', methods=['GET','POST'])
def contact():
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            subject = request.form.get('subject', '').strip()
            message = request.form.get('message', '').strip()
            
            if not all([name, email, subject, message]):
                flash('All fields are required.', 'danger')
                return redirect(url_for('contact'))
            
            # Send email to admin
            send_email(
                app.config['MAIL_USERNAME'],
                f"New Contact: {subject}",
                f"Name: {name}\nEmail: {email}\nSubject: {subject}\n\nMessage:\n{message}"
            )
            
            flash('Thank you! Your message has been sent. We will get back to you soon.', 'success')
            return redirect(url_for('contact'))
        except Exception as e:
            flash(f'Error sending message: {str(e)}', 'danger')
    
    return render_template('contact.html')

# ═══════════════════════════════════════════════════════════════════════════════
#  USER AUTH
# ═══════════════════════════════════════════════════════════════════════════════
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        try:
            name     = request.form.get('name', '').strip()
            email    = request.form.get('email', '').strip()
            phone    = request.form.get('phone', '').strip()
            password = request.form.get('password', '')

            if not all([name, email, password]):
                flash('Name, email, and password are required.', 'danger')
                return redirect(url_for('register'))

            if User.query.filter_by(email=email).first():
                flash('Email already registered.', 'danger')
                return redirect(url_for('register'))

            user = User(name=name, email=email, phone=phone, password=hash_password(password))
            db.session.add(user)
            db.session.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash(f'Registration error: {str(e)}', 'danger')
    return render_template('register.html')


@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        try:
            email    = request.form.get('email', '').strip()
            password = hash_password(request.form.get('password', ''))

            user = User.query.filter_by(email=email, password=password).first()
            if user:
                session['loggedin'] = True
                session['user_id']  = user.id
                session['name']     = user.name
                session['email']    = user.email
                session['role']     = 'user'
                flash(f"Welcome back, {user.name}!", 'success')
                return redirect(url_for('user_dashboard'))
            flash('Invalid email or password.', 'danger')
        except Exception as e:
            flash(f'Login error: {str(e)}', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# ═══════════════════════════════════════════════════════════════════════════════
#  PASSWORD RESET
# ═══════════════════════════════════════════════════════════════════════════════
@app.route('/forgot-password', methods=['GET','POST'])
def forgot_password():
    if request.method == 'POST':
        try:
            email = request.form.get('email', '').strip()
            user = User.query.filter_by(email=email).first()
            
            if not user:
                # Don't reveal if email exists for security
                flash('If an account exists with this email, a reset link will be sent.', 'info')
                return redirect(url_for('login'))
            
            # Generate reset token
            token = secrets.token_urlsafe(32)
            reset_tokens[token] = {
                'email': email,
                'type': 'user',
                'expires': datetime.utcnow() + timedelta(hours=1)
            }
            
            # Send reset email
            reset_link = url_for('reset_password', token=token, _external=True)
            send_email(
                email,
                'CyberShield - Password Reset Request',
                f'Dear {user.name},\n\nClick the link below to reset your password:\n{reset_link}\n\n'
                f'This link will expire in 1 hour.\n\n'
                f'If you did not request this, please ignore this email.\n\n'
                f'CyberShield Team'
            )
            
            flash('A password reset link has been sent to your email.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
    
    return render_template('forgot_password.html')


@app.route('/reset-password/<token>', methods=['GET','POST'])
def reset_password(token):
    # Check if token is valid
    if token not in reset_tokens:
        flash('Invalid or expired reset link.', 'danger')
        return redirect(url_for('login'))
    
    token_data = reset_tokens[token]
    if token_data['expires'] < datetime.utcnow():
        del reset_tokens[token]
        flash('Reset link has expired. Please request a new one.', 'danger')
        return redirect(url_for('forgot_password'))
    
    if request.method == 'POST':
        try:
            password = request.form.get('password', '')
            confirm_password = request.form.get('confirm_password', '')
            
            if not password or password != confirm_password:
                flash('Passwords do not match.', 'danger')
                return redirect(url_for('reset_password', token=token))
            
            if len(password) < 6:
                flash('Password must be at least 6 characters long.', 'danger')
                return redirect(url_for('reset_password', token=token))
            
            # Update user password
            user = User.query.filter_by(email=token_data['email']).first()
            if user:
                user.password = hash_password(password)
                db.session.commit()
                
                # Send confirmation email
                send_email(
                    user.email,
                    'CyberShield - Password Changed',
                    f'Dear {user.name},\n\nYour password has been successfully changed.\n\n'
                    f'If you did not make this change, please contact support.\n\n'
                    f'CyberShield Team'
                )
                
                # Remove used token
                del reset_tokens[token]
                
                flash('Password has been reset. Please login with your new password.', 'success')
                return redirect(url_for('login'))
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
    
    return render_template('reset_password.html', token=token)


@app.route('/admin/forgot-password', methods=['GET','POST'])
def admin_forgot_password():
    if request.method == 'POST':
        try:
            email = request.form.get('email', '').strip()
            admin = Admin.query.filter_by(email=email).first()
            
            if not admin:
                # Don't reveal if email exists for security
                flash('If an admin account exists with this email, a reset link will be sent.', 'info')
                return redirect(url_for('admin_login'))
            
            # Generate reset token
            token = secrets.token_urlsafe(32)
            reset_tokens[token] = {
                'email': email,
                'type': 'admin',
                'expires': datetime.utcnow() + timedelta(hours=1)
            }
            
            # Send reset email
            reset_link = url_for('admin_reset_password', token=token, _external=True)
            send_email(
                email,
                'CyberShield - Admin Password Reset Request',
                f'Dear {admin.name},\n\nClick the link below to reset your admin password:\n{reset_link}\n\n'
                f'This link will expire in 1 hour.\n\n'
                f'If you did not request this, please ignore this email.\n\n'
                f'CyberShield Team'
            )
            
            flash('A password reset link has been sent to your email.', 'success')
            return redirect(url_for('admin_login'))
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
    
    return render_template('admin_forgot_password.html')


@app.route('/admin/reset-password/<token>', methods=['GET','POST'])
def admin_reset_password(token):
    # Check if token is valid
    if token not in reset_tokens:
        flash('Invalid or expired reset link.', 'danger')
        return redirect(url_for('admin_login'))
    
    token_data = reset_tokens[token]
    if token_data['expires'] < datetime.utcnow() or token_data['type'] != 'admin':
        if token in reset_tokens:
            del reset_tokens[token]
        flash('Reset link has expired or is invalid. Please request a new one.', 'danger')
        return redirect(url_for('admin_forgot_password'))
    
    if request.method == 'POST':
        try:
            password = request.form.get('password', '')
            confirm_password = request.form.get('confirm_password', '')
            
            if not password or password != confirm_password:
                flash('Passwords do not match.', 'danger')
                return redirect(url_for('admin_reset_password', token=token))
            
            if len(password) < 6:
                flash('Password must be at least 6 characters long.', 'danger')
                return redirect(url_for('admin_reset_password', token=token))
            
            # Update admin password
            admin = Admin.query.filter_by(email=token_data['email']).first()
            if admin:
                admin.password = hash_password(password)
                db.session.commit()
                
                # Send confirmation email
                send_email(
                    admin.email,
                    'CyberShield - Admin Password Changed',
                    f'Dear {admin.name},\n\nYour admin password has been successfully changed.\n\n'
                    f'If you did not make this change, please contact support immediately.\n\n'
                    f'CyberShield Team'
                )
                
                # Remove used token
                del reset_tokens[token]
                
                flash('Password has been reset. Please login with your new password.', 'success')
                return redirect(url_for('admin_login'))
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
    
    return render_template('admin_reset_password.html', token=token)

# ═══════════════════════════════════════════════════════════════════════════════
#  ADMIN AUTH
# ═══════════════════════════════════════════════════════════════════════════════
@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        try:
            email    = request.form.get('email', '').strip()
            password = hash_password(request.form.get('password', ''))

            admin = Admin.query.filter_by(email=email, password=password).first()
            if admin:
                session['loggedin'] = True
                session['admin_id'] = admin.id
                session['name']     = admin.name
                session['email']    = admin.email
                session['role']     = 'admin'
                flash(f"Welcome Admin {admin.name}!", 'success')
                return redirect(url_for('admin_dashboard'))
            flash('Invalid admin credentials.', 'danger')
        except Exception as e:
            flash(f'Login error: {str(e)}', 'danger')
    return render_template('admin_login.html')

# ═══════════════════════════════════════════════════════════════════════════════
#  USER DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
@app.route('/dashboard')
def user_dashboard():
    if not session.get('loggedin') or session.get('role') != 'user':
        return redirect(url_for('login'))

    try:
        complaints = Complaint.query.filter_by(user_id=session.get('user_id')).order_by(Complaint.filed_date.desc()).all()
        
        # Convert to dict format for template compatibility
        complaints_dict = []
        for c in complaints:
            d = c.to_dict()
            d['user_name'] = session.get('name')
            complaints_dict.append(d)
        
        stats = {
            'total':    len(complaints),
            'open':     sum(1 for c in complaints if c.status == 'Open'),
            'review':   sum(1 for c in complaints if c.status == 'In Review'),
            'resolved': sum(1 for c in complaints if c.status == 'Resolved'),
        }
        return render_template('user_dashboard.html', complaints=complaints_dict, stats=stats)
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'danger')
        return redirect(url_for('home'))

# ═══════════════════════════════════════════════════════════════════════════════
#  FILE COMPLAINT
# ═══════════════════════════════════════════════════════════════════════════════
@app.route('/file-complaint', methods=['GET','POST'])
def file_complaint():
    if not session.get('loggedin') or session.get('role') != 'user':
        return redirect(url_for('login'))

    if request.method == 'POST':
        try:
            description   = request.form.get('description', '').strip()
            incident_date = request.form.get('incident_date', '')
            
            if not description or not incident_date:
                flash('Description and incident date are required.', 'danger')
                return redirect(url_for('file_complaint'))
            
            # Handle file upload (required)
            if 'evidence_file' not in request.files:
                flash('Evidence file is required.', 'danger')
                return redirect(url_for('file_complaint'))
            
            file = request.files['evidence_file']
            if file.filename == '':
                flash('Please select a file to upload.', 'danger')
                return redirect(url_for('file_complaint'))
            
            # Save uploaded file
            evidence_path = save_upload_file(file)
            if not evidence_path:
                flash('Invalid file type. Allowed: Images, PDF, Word Documents (Max 5MB).', 'danger')
                return redirect(url_for('file_complaint'))
            
            # Convert string date to date object
            incident_date_obj = datetime.strptime(incident_date, '%Y-%m-%d').date()
            
            case_id = generate_case_id()

            # AI Classification
            ai_result   = predict_complaint(description)
            crime_type  = ai_result['crime_type']
            confidence  = ai_result['confidence']
            priority    = ai_result['priority']
            sentiment   = ai_result['sentiment']

            complaint = Complaint(
                case_id=case_id,
                user_id=session.get('user_id'),
                description=description,
                incident_date=incident_date_obj,
                evidence_url=evidence_path,
                crime_type=crime_type,
                ai_confidence=confidence,
                priority=priority,
                sentiment=sentiment,
                status='Open'
            )
            db.session.add(complaint)
            db.session.commit()

            # Email notification to user
            send_email(
                session.get('email'),
                f"Complaint {case_id} Filed Successfully",
                f"Dear {session.get('name')},\n\nYour complaint {case_id} has been filed with evidence.\n"
                f"AI Classification: {crime_type} (Confidence: {confidence}%)\n"
                f"Priority: {priority}\n\nWe will update you on any progress.\n\n"
                f"CyberShield Team"
            )

            flash(f'Complaint {case_id} filed! AI classified as: {crime_type}', 'success')
            return redirect(url_for('track_complaint', case_id=case_id))
        except Exception as e:
            flash(f'Error filing complaint: {str(e)}', 'danger')

    return render_template('file_complaint.html')


# ── Download/View uploaded evidence ──────────────────────────────────────────
@app.route('/uploads/<filename>')
def download_evidence(filename):
    """Serve uploaded evidence files"""
    try:
        from flask import send_file
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(filename))
        if os.path.exists(filepath):
            return send_file(filepath, as_attachment=True)
        else:
            flash('File not found.', 'danger')
            return redirect(url_for('user_dashboard'))
    except Exception as e:
        flash(f'Error downloading file: {str(e)}', 'danger')
        return redirect(url_for('user_dashboard'))


# ── AI classify endpoint (AJAX) ──────────────────────────────────────────────
@app.route('/api/classify', methods=['POST'])
def api_classify():
    text = request.json.get('text', '')
    if len(text) < 10:
        return jsonify({})
    result = predict_complaint(text)
    return jsonify(result)

# ═══════════════════════════════════════════════════════════════════════════════
#  TRACK COMPLAINT
# ═══════════════════════════════════════════════════════════════════════════════
@app.route('/track', methods=['GET','POST'])
def track():
    complaint = None
    if request.method == 'POST':
        try:
            case_id = request.form.get('case_id', '').strip().upper()
            complaint_obj = Complaint.query.filter_by(case_id=case_id).first()
            if complaint_obj:
                user = User.query.get(complaint_obj.user_id)
                complaint = complaint_obj.to_dict()
                complaint['user_name'] = user.name if user else ''
            else:
                flash('Case ID not found.', 'danger')
        except Exception as e:
            flash(f'Error tracking complaint: {str(e)}', 'danger')
    return render_template('track.html', complaint=complaint)


@app.route('/track/<case_id>')
def track_complaint(case_id):
    try:
        complaint_obj = Complaint.query.filter_by(case_id=case_id).first()
        if complaint_obj:
            user = User.query.get(complaint_obj.user_id)
            complaint = complaint_obj.to_dict()
            complaint['user_name'] = user.name if user else ''
        else:
            complaint = None
    except Exception:
        complaint = None
    return render_template('track.html', complaint=complaint)

# ═══════════════════════════════════════════════════════════════════════════════
#  ADMIN DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('loggedin') or session.get('role') != 'admin':
        return redirect(url_for('admin_login'))

    try:
        complaints = Complaint.query.all()
        recent = Complaint.query.order_by(Complaint.filed_date.desc()).limit(8).all()
        
        # Convert to dict format
        recent_dict = []
        for c in recent:
            d = c.to_dict()
            user = User.query.get(c.user_id)
            d['user_name'] = user.name if user else ''
            recent_dict.append(d)

        stats = {
            'total': len(complaints),
            'open': sum(1 for c in complaints if c.status == 'Open'),
            'resolved': sum(1 for c in complaints if c.status == 'Resolved'),
            'high_priority': sum(1 for c in complaints if c.priority == 'High'),
            'total_users': User.query.count(),
        }

        # Crime type distribution
        crime_dist = {}
        for c in complaints:
            crime_dist[c.crime_type] = crime_dist.get(c.crime_type, 0) + 1
        crime_dist_list = [{'crime_type': k, 'cnt': v} for k, v in sorted(crime_dist.items(), key=lambda x: x[1], reverse=True)]

        # Monthly data (simplified for SQLite)
        monthly = [{'month': datetime.now().strftime('%b'), 'cnt': len(complaints)}]

        return render_template('admin_dashboard.html', stats=stats,
                               recent=recent_dict, crime_dist=crime_dist_list, monthly=monthly)
    except Exception as e:
        flash(f'Dashboard error: {str(e)}', 'danger')
        return render_template('admin_dashboard.html', stats={}, recent=[], crime_dist=[], monthly=[])


# ── All cases ────────────────────────────────────────────────────────────────
@app.route('/admin/cases')
def admin_cases():
    if not session.get('loggedin') or session.get('role') != 'admin':
        return redirect(url_for('admin_login'))

    try:
        status_filter   = request.args.get('status', '')
        priority_filter = request.args.get('priority', '')
        type_filter     = request.args.get('type', '')
        search          = request.args.get('search', '')

        query = Complaint.query
        if status_filter:
            query = query.filter_by(status=status_filter)
        if priority_filter:
            query = query.filter_by(priority=priority_filter)
        if type_filter:
            query = query.filter_by(crime_type=type_filter)
        if search:
            query = query.filter((Complaint.case_id.contains(search)) | 
                               (Complaint.description.contains(search)))
        
        complaints_obj = query.order_by(Complaint.filed_date.desc()).all()
        
        # Convert to dict format
        complaints = []
        for c in complaints_obj:
            d = c.to_dict()
            user = User.query.get(c.user_id)
            d['user_name'] = user.name if user else ''
            complaints.append(d)
        
        return render_template('admin_cases.html', complaints=complaints,
                               status_filter=status_filter, priority_filter=priority_filter,
                               type_filter=type_filter, search=search)
    except Exception as e:
        flash(f'Error loading cases: {str(e)}', 'danger')
        return render_template('admin_cases.html', complaints=[],
                               status_filter='', priority_filter='', type_filter='', search='')


# ── Case detail & update ──────────────────────────────────────────────────────
@app.route('/admin/case/<case_id>', methods=['GET','POST'])
def admin_case_detail(case_id):
    if not session.get('loggedin') or session.get('role') != 'admin':
        return redirect(url_for('admin_login'))

    try:
        complaint_obj = Complaint.query.filter_by(case_id=case_id).first()
        if not complaint_obj:
            flash('Case not found.', 'danger')
            return redirect(url_for('admin_cases'))

        if request.method == 'POST':
            new_status = request.form.get('status', '')
            notes = request.form.get('notes', '')
            complaint_obj.status = new_status
            complaint_obj.admin_notes = notes
            db.session.commit()

            # Email notification to user
            user = User.query.get(complaint_obj.user_id)
            if user:
                send_email(
                    user.email,
                    f"Update on your complaint {case_id}",
                    f"Dear {user.name},\n\nYour complaint {case_id} status has been updated to: {new_status}\n\n"
                    f"Admin Notes: {notes}\n\nCyberShield Team"
                )
            flash(f'Case {case_id} updated to {new_status}', 'success')
            return redirect(url_for('admin_case_detail', case_id=case_id))

        complaint = complaint_obj.to_dict()
        user = User.query.get(complaint_obj.user_id)
        complaint['user_name'] = user.name if user else ''
        complaint['user_email'] = user.email if user else ''
        complaint['user_phone'] = user.phone if user else ''

        # Similar cases
        similar_obj = Complaint.query.filter(
            Complaint.crime_type == complaint_obj.crime_type,
            Complaint.case_id != case_id
        ).order_by(Complaint.filed_date.desc()).limit(5).all()
        similar = [s.to_dict() for s in similar_obj]

        return render_template('admin_case_detail.html', complaint=complaint, similar=similar)
    except Exception as e:
        flash(f'Error loading case: {str(e)}', 'danger')
        return render_template('admin_case_detail.html', complaint=None, similar=[])


# ═══════════════════════════════════════════════════════════════════════════════
#  ANALYTICS API (for charts)
# ═══════════════════════════════════════════════════════════════════════════════
@app.route('/admin/analytics/data')
def analytics_data():
    if not session.get('loggedin') or session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 401
    try:
        complaints = Complaint.query.all()
        
        # Crime type distribution
        types = {}
        for c in complaints:
            types[c.crime_type] = types.get(c.crime_type, 0) + 1
        types_list = [{'crime_type': k, 'cnt': v} for k, v in types.items()]
        
        # Status distribution
        statuses = {}
        for c in complaints:
            statuses[c.status] = statuses.get(c.status, 0) + 1
        statuses_list = [{'status': k, 'cnt': v} for k, v in statuses.items()]
        
        # Priority distribution
        priorities = {}
        for c in complaints:
            priorities[c.priority] = priorities.get(c.priority, 0) + 1
        priorities_list = [{'priority': k, 'cnt': v} for k, v in priorities.items()]
        
        return jsonify({'types': types_list, 'statuses': statuses_list, 'priorities': priorities_list})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
