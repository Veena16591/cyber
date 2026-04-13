#!/usr/bin/env python
from app import db, Admin, User, app, hash_password

with app.app_context():
    print("=== DATABASE CHECK ===\n")
    
    # Check admins
    admin = Admin.query.filter_by(email='admin@cybershield.com').first()
    if admin:
        print(f'✓ Admin found: {admin.email}')
        print(f'  Password hash: {admin.password}')
        test_hash = hash_password('admin123')
        print(f'  Test hash: {test_hash}')
        print(f'  Match: {admin.password == test_hash}')
    else:
        print('✗ Admin NOT found')
    
    # Check all users
    users = User.query.all()
    print(f'\n✓ Total users in DB: {len(users)}')
    for u in users:
        print(f'  - {u.email} / {u.name}')
    
    # Check all admins
    admins = Admin.query.all()
    print(f'\n✓ Total admins in DB: {len(admins)}')
    for a in admins:
        print(f'  - {a.email} / {a.name}')
    
    # Check complaints
    from app import Complaint
    complaints = Complaint.query.all()
    print(f'\n✓ Total complaints in DB: {len(complaints)}')
