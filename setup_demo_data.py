"""
Setup Script - Initialize Database and Add Demo Data
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import app, db, User, Admin, Criminal, Complaint, Notification
from datetime import datetime, timedelta
import random

def setup_database():
    """Create all database tables"""
    with app.app_context():
        db.create_all()
        print("✓ Database tables created")

def add_demo_admin():
    """Add demo admin user"""
    with app.app_context():
        if not Admin.query.filter_by(email='admin@cybercrime.gov').first():
            admin = Admin(
                name='Cyber Crime Officer',
                email='admin@cybercrime.gov'
            )
            admin.set_password('Admin@123')
            db.session.add(admin)
            db.session.commit()
            print("✓ Demo Admin added: admin@cybercrime.gov / Admin@123")

def add_demo_users():
    """Add demo citizen users"""
    with app.app_context():
        users_data = [
            ('Raj Kumar', 'raj@example.com', '9876543210'),
            ('Priya Singh', 'priya@example.com', '9876543211'),
            ('Amit Patel', 'amit@example.com', '9876543212'),
        ]
        
        for name, email, phone in users_data:
            if not User.query.filter_by(email=email).first():
                user = User(name=name, email=email, phone=phone)
                user.set_password('User@123')
                db.session.add(user)
        
        db.session.commit()
        print(f"✓ Added {len(users_data)} demo users")

def add_demo_criminals():
    """Add demo criminal records"""
    with app.app_context():
        criminals_data = [
            {
                'name': 'Vijay Shankar',
                'phone_number': '9111111111',
                'address': '123 Dark Street, Mumbai, Maharashtra',
                'crime_type': 'Phishing & Identity Theft',
                'status': 'Active',
                'gender': 'Male',
                'dob': datetime(1985, 5, 15).date(),
                'note': 'Known for phishing scams targeting banking customers'
            },
            {
                'name': 'Neha Gupta',
                'phone_number': '9222222222',
                'address': '456 Cyber Lane, Delhi, Delhi',
                'crime_type': 'Online Fraud',
                'status': 'Active',
                'gender': 'Female',
                'dob': datetime(1988, 8, 20).date(),
                'note': 'Operates fake e-commerce websites'
            },
            {
                'name': 'Ramesh Verma',
                'phone_number': '9333333333',
                'address': '789 Tech Road, Bangalore, Karnataka',
                'crime_type': 'Hacking',
                'status': 'Active',
                'gender': 'Male',
                'dob': datetime(1990, 3, 10).date(),
                'note': 'Unauthorized access to email and financial accounts'
            },
            {
                'name': 'Kavya Reddy',
                'phone_number': '9444444444',
                'address': '321 Cyber Hub, Hyderabad, Telangana',
                'crime_type': 'Cyberstalking',
                'status': 'Inactive',
                'gender': 'Female',
                'dob': datetime(1992, 12, 5).date(),
                'note': 'Harassment and threats through social media'
            },
            {
                'name': 'Arjun Singh',
                'phone_number': '9555555555',
                'address': '654 Tech Street, Pune, Maharashtra',
                'crime_type': 'Cryptocurrency Fraud',
                'status': 'Active',
                'gender': 'Male',
                'dob': datetime(1987, 6, 18).date(),
                'note': 'Operates Ponzi schemes in cryptocurrency'
            },
        ]
        
        for criminal_data in criminals_data:
            if not Criminal.query.filter_by(name=criminal_data['name']).first():
                criminal = Criminal(**criminal_data)
                db.session.add(criminal)
        
        db.session.commit()
        print(f"✓ Added {len(criminals_data)} demo criminals")

def add_demo_complaints():
    """Add demo complaints for statistics"""
    with app.app_context():
        user1 = User.query.filter_by(email='raj@example.com').first()
        user2 = User.query.filter_by(email='priya@example.com').first()
        user3 = User.query.filter_by(email='amit@example.com').first()
        
        complaints_data = [
            {
                'case_id': 'CC-2024-1001',
                'user_id': user1.id if user1 else 1,
                'description': 'Received a fake email from SBI asking to verify account. Lost ₹45,000.',
                'crime_type': 'Phishing',
                'location': 'Mumbai, Maharashtra',
                'priority': 'High',
                'status': 'Resolved',
                'evidence_filename': 'evidence_phishing_001.pdf',
                'filed_date': datetime.now() - timedelta(days=30),
                'admin_notes': 'Account recovered, funds traced to intermediary account'
            },
            {
                'case_id': 'CC-2024-1002',
                'user_id': user1.id if user1 else 1,
                'description': 'Unauthorized access to Gmail account. Attacker sent spam to all contacts.',
                'crime_type': 'Hacking',
                'location': 'Delhi, Delhi',
                'priority': 'High',
                'status': 'In Review',
                'evidence_filename': 'evidence_hacking_001.pdf',
                'filed_date': datetime.now() - timedelta(days=20),
                'admin_notes': 'Account secured, investigating access source'
            },
            {
                'case_id': 'CC-2024-1003',
                'user_id': user2.id if user2 else 2,
                'description': 'Ordered laptop from fake e-commerce website. Payment made but product not delivered.',
                'crime_type': 'Online Shopping Fraud',
                'location': 'Bangalore, Karnataka',
                'priority': 'Medium',
                'status': 'Open',
                'evidence_filename': 'evidence_fraud_001.pdf',
                'filed_date': datetime.now() - timedelta(days=15),
            },
            {
                'case_id': 'CC-2024-1004',
                'user_id': user2.id if user2 else 2,
                'description': 'Receiving continuous threatening messages and morphed photos on WhatsApp.',
                'crime_type': 'Cyberstalking',
                'location': 'Hyderabad, Telangana',
                'priority': 'High',
                'status': 'In Review',
                'evidence_filename': 'evidence_stalking_001.pdf',
                'filed_date': datetime.now() - timedelta(days=10),
                'admin_notes': 'Coordinating with cyber cell for sender identification'
            },
            {
                'case_id': 'CC-2024-1005',
                'user_id': user3.id if user3 else 3,
                'description': 'Lost ₹1,50,000 in fake crypto investment scheme promising 40% monthly returns.',
                'crime_type': 'Cryptocurrency Fraud',
                'location': 'Pune, Maharashtra',
                'priority': 'High',
                'status': 'Open',
                'evidence_filename': 'evidence_crypto_001.pdf',
                'filed_date': datetime.now() - timedelta(days=5),
            },
            {
                'case_id': 'CC-2024-1006',
                'user_id': user3.id if user3 else 3,
                'description': 'Fake loan approval messages with link to phishing website.',
                'crime_type': 'Phishing',
                'location': 'Chennai, Tamil Nadu',
                'priority': 'Medium',
                'status': 'Open',
                'evidence_filename': 'evidence_phishing_002.pdf',
                'filed_date': datetime.now() - timedelta(days=3),
            },
        ]
        
        for complaint_data in complaints_data:
            if not Complaint.query.filter_by(case_id=complaint_data['case_id']).first():
                complaint = Complaint(**complaint_data)
                db.session.add(complaint)
        
        db.session.commit()
        print(f"✓ Added {len(complaints_data)} demo complaints")

def add_demo_notifications():
    """Add demo notifications"""
    with app.app_context():
        admin = Admin.query.filter_by(email='admin@cybercrime.gov').first()
        user = User.query.first()
        
        if admin:
            # Admin notifications
            admin_notifs = [
                {
                    'type': 'case_filed',
                    'title': 'New Complaint Filed',
                    'message': 'High priority phishing complaint filed by Raj Kumar',
                    'admin_id': admin.id,
                    'case_id': 'CC-2024-1001',
                    'is_read': True
                },
                {
                    'type': 'case_filed',
                    'title': 'New Complaint Filed',
                    'message': 'Cyberstalking complaint filed by Priya Singh',
                    'admin_id': admin.id,
                    'case_id': 'CC-2024-1004',
                    'is_read': False
                },
            ]
            
            for notif_data in admin_notifs:
                if not Notification.query.filter_by(case_id=notif_data.get('case_id'), admin_id=notif_data.get('admin_id')).first():
                    notif = Notification(**notif_data)
                    db.session.add(notif)
        
        if user:
            # User notifications
            user_notifs = [
                {
                    'type': 'case_filed',
                    'title': 'Complaint Submitted',
                    'message': 'Your complaint has been successfully filed. Case ID: CC-2024-1001',
                    'user_id': user.id,
                    'case_id': 'CC-2024-1001',
                    'is_read': True
                },
                {
                    'type': 'case_updated',
                    'title': 'Case Status Updated',
                    'message': 'Your case CC-2024-1001 has been updated to Resolved',
                    'user_id': user.id,
                    'case_id': 'CC-2024-1001',
                    'is_read': True
                },
                {
                    'type': 'message',
                    'title': 'Admin Message',
                    'message': 'Please check for additional documentation needed for your case',
                    'user_id': user.id,
                    'is_read': False
                },
            ]
            
            for notif_data in user_notifs:
                notif = Notification(**notif_data)
                db.session.add(notif)
        
        db.session.commit()
        print("✓ Added demo notifications")

if __name__ == '__main__':
    print("=" * 60)
    print("CYBER CRIME PORTAL - Database Setup")
    print("=" * 60)
    
    try:
        setup_database()
        add_demo_admin()
        add_demo_users()
        add_demo_criminals()
        add_demo_complaints()
        add_demo_notifications()
        
        print("\n" + "=" * 60)
        print("✓ Setup Complete!")
        print("=" * 60)
        print("\n📌 Demo Credentials:\n")
        print("  ADMIN LOGIN:")
        print("    Email: admin@cybercrime.gov")
        print("    Password: Admin@123\n")
        print("  USER LOGIN (Examples):")
        print("    Email: raj@example.com")
        print("    Email: priya@example.com")
        print("    Email: amit@example.com")
        print("    Password: User@123 (for all)\n")
        print("  ADMIN REGISTRATION KEY: ADMIN2024\n")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
