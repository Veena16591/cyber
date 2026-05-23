from app import app, Complaint, Notification
from sqlalchemy import or_, and_

with app.app_context():
    user_id = 2
    complaints = Complaint.query.filter(Complaint.user_id == user_id).all()
    print('User 2 complaints:', [(c.case_id, c.user_id) for c in complaints])
    owned_case_ids = [c.case_id for c in complaints]
    print('Owned case IDs:', owned_case_ids)
    
    notification_filters = [Notification.user_id == user_id]
    if owned_case_ids:
        notification_filters.append(and_(Notification.user_id == None, Notification.case_id.in_(owned_case_ids)))
    
    notifs = Notification.query.filter(or_(*notification_filters)).order_by(Notification.created_at.desc()).all()
    print(f'Notifications found: {len(notifs)}')
    for n in notifs:
        print(f"  ID:{n.id} Type:{n.type} Title:{n.title} User:{n.user_id} Admin:{n.admin_id} Case:{n.case_id} Read:{n.is_read}")
