from app import app, db, User, Complaint, Notification
import json

with app.app_context():
    # Find all users
    users = User.query.all()
    print(f"Total Users: {len(users)}")
    
    for user in users:
        print(f"\nUser: {user.name} (ID: {user.id})")
        # Find complaints for this user
        complaints = Complaint.query.filter_by(user_id=user.id).all()
        print(f"  Complaints: {[c.case_id for c in complaints]}")
        
        # Find notifications for this user
        notifs = Notification.query.filter_by(user_id=user.id).all()
        print(f"  Notifications: {len(notifs)}")
        for n in notifs:
            print(f"    ID: {n.id} Type: {n.type} Title: {n.title} Case: {n.case_id} Message: {n.message[:30]}...")

    # Find notifications with NO user_id but matching case_id
    orphan_notifs = Notification.query.filter_by(user_id=None).all()
    print(f"\nOrphan Notifications (user_id=None): {len(orphan_notifs)}")
    for n in orphan_notifs:
        print(f"    ID: {n.id} Case: {n.case_id} AdminID: {n.admin_id} Title: {n.title}")
