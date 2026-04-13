#!/usr/bin/env python
from app import db, Admin, User, app, hash_password

with app.app_context():
    # Remove old admin if exists
    old_admin = Admin.query.filter_by(email='admin@cybershield.com').first()
    if old_admin:
        db.session.delete(old_admin)
        db.session.commit()
        print("✓ Deleted old admin account")
    
    # Create new admin with expected credentials
    admin_pwd = hash_password('Admin@123')
    admin = Admin(name='Administrator', email='admin@cybercrime.gov', password=admin_pwd)
    db.session.add(admin)
    db.session.commit()
    print("✓ Created admin account:")
    print(f"  Email: admin@cybercrime.gov")
    print(f"  Password: Admin@123")
    
    # Verify
    test_admin = Admin.query.filter_by(email='admin@cybercrime.gov').first()
    if test_admin:
        test_hash = hash_password('Admin@123')
        print(f"\n✓ Verification: {test_admin.password == test_hash}")
