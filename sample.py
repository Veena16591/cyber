"""
sample.py — CyberShield Demo Data Seeder
========================================
Run once to populate the database with rich, realistic sample data
for demos and guide presentations.

    python sample.py
"""
import os, sys
from datetime import datetime, date, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from app import app, db, User, Admin, Criminal, Case, Complaint, hash_password

# ═══════════════════════════════════════════════════════════════════════════════
#  USERS
# ═══════════════════════════════════════════════════════════════════════════════
USERS = [
    {"name": "Ravi Kumar",    "email": "ravi.kumar@example.com",    "phone": "9876543210", "password": "user123"},
    {"name": "Priya Sharma",  "email": "priya.sharma@example.com",  "phone": "9845012345", "password": "user123"},
    {"name": "Amit Patel",    "email": "amit.patel@example.com",    "phone": "9731234567", "password": "user123"},
    {"name": "Sunita Reddy",  "email": "sunita.reddy@example.com",  "phone": "9901234567", "password": "user123"},
    {"name": "Vikram Singh",  "email": "vikram.singh@example.com",  "phone": "9123456780", "password": "user123"},
    {"name": "Deepa Nair",    "email": "deepa.nair@example.com",    "phone": "9812345678", "password": "user123"},
    {"name": "Arjun Mehta",   "email": "arjun.mehta@example.com",   "phone": "9988776655", "password": "user123"},
    {"name": "Kavya Iyer",    "email": "kavya.iyer@example.com",    "phone": "9700011223", "password": "user123"},
]

# ═══════════════════════════════════════════════════════════════════════════════
#  CASE RECORDS  (linked to criminals — CASE-2024-XXX format)
# ═══════════════════════════════════════════════════════════════════════════════
CASES = [
    {
        "case_number": "CASE-2024-001",
        "title": "SBI Online Banking Fraud — Unauthorized OTP Transfer",
        "description": "Accused impersonated SBI customer care and convinced victim to share OTP. Rs 2.4 lakhs transferred to mule accounts within 8 minutes. Three bank accounts used to layer funds.",
        "crime_type": "Online Financial Fraud",
        "status": "Under Investigation",
        "location": "Bengaluru, Karnataka",
        "officer_assigned": "Inspector D. Naik (Cyber Crime Cell)",
    },
    {
        "case_number": "CASE-2024-002",
        "title": "Phishing Campaign — Fake Income Tax Portal",
        "description": "Suspect registered domain 'incometax-refund-gov.in' mimicking official IT portal. Over 340 government employees submitted PAN and Aadhaar details. Credentials sold on dark web forums.",
        "crime_type": "Phishing",
        "status": "Chargesheet Filed",
        "location": "Hyderabad, Telangana",
        "officer_assigned": "SI R. Mehta (Cyber Crime Unit)",
    },
    {
        "case_number": "CASE-2024-003",
        "title": "Ransomware Attack — Apollo Hospitals Network",
        "description": "LockBit 3.0 ransomware deployed across hospital servers. 12,000 patient records encrypted. Attackers demanded 5 BTC (~Rs 1.8 crore). Hospital operations disrupted for 72 hours.",
        "crime_type": "Ransomware / Malware",
        "status": "Resolved",
        "location": "Mumbai, Maharashtra",
        "officer_assigned": "Inspector K. Iyer (CERT-In Liaison)",
    },
    {
        "case_number": "CASE-2024-004",
        "title": "Social Media Identity Theft — Fake Business Profiles",
        "description": "Accused created 14 fake Instagram and Facebook pages impersonating local boutique owners. Collected advance payments from 60+ customers for goods never delivered. Total fraud: Rs 8.2 lakhs.",
        "crime_type": "Identity Theft",
        "status": "Open",
        "location": "Delhi, NCR",
        "officer_assigned": "SI P. Joshi (Economic Offences Wing)",
    },
    {
        "case_number": "CASE-2024-005",
        "title": "Cyberstalking & Blackmail — Intimate Images",
        "description": "Accused used fake social media account to befriend victim, obtained private photos under false pretenses, then demanded Rs 50,000 monthly or threatened to distribute images to victim's family.",
        "crime_type": "Cyberstalking",
        "status": "Under Investigation",
        "location": "Chennai, Tamil Nadu",
        "officer_assigned": "Inspector S. Rao (Women Cyber Cell)",
    },
    {
        "case_number": "CASE-2024-006",
        "title": "Cryptocurrency Investment Scam — Rs 45 Lakh Fraud",
        "description": "Accused operated fake crypto trading platform 'CryptoProfitIndia'. Showed fabricated returns of 300% to lure investors. Collected Rs 45 lakhs from 28 victims before shutting down.",
        "crime_type": "Cryptocurrency Fraud",
        "status": "Open",
        "location": "Pune, Maharashtra",
        "officer_assigned": "Inspector V. Kulkarni (Cyber Crime Branch)",
    },
    {
        "case_number": "CASE-2024-007",
        "title": "SIM Swap Fraud — Multiple Bank Accounts Drained",
        "description": "Accused bribed telecom employee to illegally swap SIM cards of 6 victims. Used new SIMs to intercept OTPs and drain savings accounts. Total loss: Rs 18.6 lakhs across 4 banks.",
        "crime_type": "SIM Swap Fraud",
        "status": "Arrested",
        "location": "Ahmedabad, Gujarat",
        "officer_assigned": "Inspector M. Shah (Cyber Crime Cell)",
    },
]

# ═══════════════════════════════════════════════════════════════════════════════
#  CRIMINALS
# ═══════════════════════════════════════════════════════════════════════════════
CRIMINALS = [
    {
        "name": "Arjun Desai",
        "phone_number": "9000012345",
        "address": "12, 3rd Cross, MG Road, Bengaluru, Karnataka - 560001",
        "crime_type": "Online Financial Fraud",
        "status": "Arrested",
        "dob": date(1990, 4, 15),
        "gender": "Male",
        "cases": ["CASE-2024-001"],
        "note": "Previously convicted in 2021 for similar SBI phishing case. Has 3 known accomplices.",
    },
    {
        "name": "Meena Krishnan",
        "phone_number": "9111122334",
        "address": "45, 2nd Avenue, Anna Nagar, Chennai, Tamil Nadu - 600040",
        "crime_type": "Phishing",
        "status": "Active",
        "dob": date(1987, 11, 22),
        "gender": "Female",
        "cases": ["CASE-2024-002"],
        "note": "Operates from cyber cafes. Known to use 15+ fake identities. Skilled in web cloning.",
    },
    {
        "name": "Rahul Verma",
        "phone_number": "9222233445",
        "address": "78, Lajpat Nagar Part-2, New Delhi - 110024",
        "crime_type": "Ransomware / Malware",
        "status": "On Bail",
        "dob": date(1985, 7, 3),
        "gender": "Male",
        "cases": ["CASE-2024-003"],
        "note": "IT background — ex-software engineer. Bail granted Oct 2024. Passport confiscated.",
    },
    {
        "name": "Pooja Nair",
        "phone_number": "9333344556",
        "address": "22, Hill Road, Bandra West, Mumbai, Maharashtra - 400050",
        "crime_type": "Identity Theft",
        "status": "Active",
        "dob": date(1993, 2, 18),
        "gender": "Female",
        "cases": ["CASE-2024-004"],
        "note": "Operates network of 4 mule accounts. Uses VPN and Tor for transactions.",
    },
    {
        "name": "Suresh Pillai",
        "phone_number": "9444455667",
        "address": "5B, 1st Main, Koramangala 6th Block, Bengaluru - 560034",
        "crime_type": "Cyberstalking",
        "status": "Arrested",
        "dob": date(1982, 9, 30),
        "gender": "Male",
        "cases": ["CASE-2024-005"],
        "note": "Prior domestic violence case in 2022. Multiple fake accounts traced to same IP.",
    },
    {
        "name": "Kiran Bose",
        "phone_number": "9555566778",
        "address": "33, Salt Lake Sector 5, Kolkata, West Bengal - 700091",
        "crime_type": "Online Financial Fraud",
        "status": "Absconding",
        "dob": date(1995, 6, 12),
        "gender": "Male",
        "cases": ["CASE-2024-001", "CASE-2024-002"],
        "note": "Last seen at Kolkata airport Dec 2023. Lookout notice issued. Alleged ringleader.",
    },
    {
        "name": "Fatima Sheikh",
        "phone_number": "9666677889",
        "address": "Plot 7, Satellite Road, Ahmedabad, Gujarat - 380015",
        "crime_type": "SIM Swap Fraud",
        "status": "Arrested",
        "dob": date(1991, 3, 25),
        "gender": "Female",
        "cases": ["CASE-2024-007"],
        "note": "Bribed Jio employee to swap SIMs. Mobile seized with 200+ victim contact details.",
    },
    {
        "name": "Devraj Kulkarni",
        "phone_number": "9777788990",
        "address": "102, Koregaon Park Lane, Pune, Maharashtra - 411001",
        "crime_type": "Cryptocurrency Fraud",
        "status": "Active",
        "dob": date(1988, 8, 14),
        "gender": "Male",
        "cases": ["CASE-2024-006"],
        "note": "MBA graduate. Created 3 shell companies. Funds traced to Dubai wallet. Currently absconding.",
    },
]

# ═══════════════════════════════════════════════════════════════════════════════
#  COMPLAINTS  (filed by users — CC-XXXX format)
# ═══════════════════════════════════════════════════════════════════════════════
COMPLAINTS = [
    {
        "user_email":    "ravi.kumar@example.com",
        "description":   "I received a call from someone claiming to be SBI customer care (caller ID showed real SBI number). They said my account was locked and asked me to share the OTP sent to my phone. Within 2 minutes, Rs 45,000 was debited. When I called back the real SBI, they said they never called me.",
        "incident_date": date(2024, 2, 14),
        "evidence_url":  "evidence_sample_001.pdf",
        "crime_type":    "Online Financial Fraud",
        "ai_confidence": 94.5,
        "priority":      "High",
        "sentiment":     "distressed",
        "status":        "In Review",
        "admin_notes":   "Verified transaction logs received from SBI. Funds traced to mule account in Bengaluru. Coordinating with bank's fraud team. Victim advised to file complaint with bank as well.",
    },
    {
        "user_email":    "priya.sharma@example.com",
        "description":   "I got an email from 'it-refund@incometax-refund-gov.in' saying I have a pending refund of Rs 12,400. The link took me to a website that looked exactly like the income tax portal. I entered my PAN, Aadhaar, and bank details before realizing the URL was fake. Please help — I think my identity has been stolen.",
        "incident_date": date(2024, 2, 20),
        "evidence_url":  "evidence_sample_002.png",
        "crime_type":    "Phishing",
        "ai_confidence": 91.2,
        "priority":      "High",
        "sentiment":     "worried",
        "status":        "Open",
        "admin_notes":   "",
    },
    {
        "user_email":    "amit.patel@example.com",
        "description":   "Someone on Instagram sent me a friend request claiming to be a stock market expert. After chatting for 2 weeks, they invited me to invest in their platform 'StockGuru Pro'. I invested Rs 75,000 in 3 installments. When I tried to withdraw my supposed profit of Rs 2 lakhs, they asked for a 15% tax payment of Rs 30,000. The account then disappeared.",
        "incident_date": date(2024, 3, 5),
        "evidence_url":  "evidence_sample_003.jpg",
        "crime_type":    "Online Financial Fraud",
        "ai_confidence": 88.7,
        "priority":      "High",
        "sentiment":     "angry",
        "status":        "Open",
        "admin_notes":   "",
    },
    {
        "user_email":    "sunita.reddy@example.com",
        "description":   "I am being stalked online by my ex-partner. He created 3 fake Instagram accounts using my photos and is sending threatening messages to my colleagues and family saying I owe him money. He also posted false reviews on my business page. I have screenshots of all messages. I am scared for my physical safety as well.",
        "incident_date": date(2024, 3, 12),
        "evidence_url":  "evidence_sample_004.pdf",
        "crime_type":    "Cyberstalking",
        "ai_confidence": 96.1,
        "priority":      "High",
        "sentiment":     "fearful",
        "status":        "In Review",
        "admin_notes":   "Case escalated to Women Cyber Cell. IP address of fake accounts requested from Meta. Victim provided with helpline number. Physical safety advisory issued.",
    },
    {
        "user_email":    "vikram.singh@example.com",
        "description":   "I bought an iPhone 15 Pro on Facebook Marketplace for Rs 58,000. The seller had 200+ positive reviews and showed me a video of the phone. After I paid via UPI, he sent a box containing stones wrapped in bubble wrap. His Facebook account is now deactivated and his phone is switched off.",
        "incident_date": date(2024, 3, 18),
        "evidence_url":  "evidence_sample_005.jpg",
        "crime_type":    "Online Shopping Fraud",
        "ai_confidence": 83.4,
        "priority":      "Medium",
        "sentiment":     "frustrated",
        "status":        "Resolved",
        "admin_notes":   "Suspect identified through UPI transaction ID. FIR registered. Bank account frozen. Victim partially compensated through bank chargeback of Rs 22,000.",
    },
    {
        "user_email":    "deepa.nair@example.com",
        "description":   "Our company email was hacked. The attacker intercepted an email thread with our vendor and changed the bank account details in a purchase order. We transferred Rs 5.8 lakhs to the wrong account before realizing. Our IT team found a suspicious login from IP 185.234.xx.xx (Romania) in the email logs.",
        "incident_date": date(2024, 3, 25),
        "evidence_url":  "evidence_sample_006.pdf",
        "crime_type":    "Business Email Compromise",
        "ai_confidence": 97.3,
        "priority":      "High",
        "sentiment":     "alarmed",
        "status":        "In Review",
        "admin_notes":   "CERT-In notified. Email headers analyzed — spoofed domain confirmed. Interpol Red Notice under consideration. Company advised to implement DMARC/DKIM.",
    },
    {
        "user_email":    "arjun.mehta@example.com",
        "description":   "I received a WhatsApp message saying I won Rs 25 lakhs in a KBC lucky draw. They said my mobile number was selected. They asked me to pay Rs 8,500 as processing fee, then Rs 15,000 as GST, then Rs 22,000 as RBI clearance. I paid all three times hoping to get the prize. Total loss: Rs 45,500.",
        "incident_date": date(2024, 4, 2),
        "evidence_url":  "evidence_sample_007.png",
        "crime_type":    "Lottery / Prize Fraud",
        "ai_confidence": 89.8,
        "priority":      "Medium",
        "sentiment":     "upset",
        "status":        "Open",
        "admin_notes":   "",
    },
    {
        "user_email":    "kavya.iyer@example.com",
        "description":   "My Jio SIM suddenly stopped working on April 8th morning. I visited the store and was told a duplicate SIM was issued at a different location using fake ID. Within those 4 hours, the attacker used OTPs to transfer Rs 1.2 lakhs from my HDFC account and applied for a Rs 2 lakh personal loan using my Aadhaar.",
        "incident_date": date(2024, 4, 8),
        "evidence_url":  "evidence_sample_008.pdf",
        "crime_type":    "SIM Swap Fraud",
        "ai_confidence": 98.1,
        "priority":      "High",
        "sentiment":     "distressed",
        "status":        "In Review",
        "admin_notes":   "Telecom provider contacted. TRAI complaint filed. HDFC bank loan application blocked. Criminal complaint filed against telecom employee who issued duplicate SIM.",
    },
    {
        "user_email":    "ravi.kumar@example.com",
        "description":   "I invested Rs 1.5 lakhs in a cryptocurrency platform called 'BitGrowIndia' after seeing their ads on YouTube. The platform showed my investment growing to Rs 4.2 lakhs in 3 months. When I requested withdrawal, they said I must pay 20% tax of Rs 84,000 first. I paid it. Then they asked for an 'international wire fee'. The site is now offline.",
        "incident_date": date(2024, 4, 15),
        "evidence_url":  "evidence_sample_009.pdf",
        "crime_type":    "Cryptocurrency Fraud",
        "ai_confidence": 95.6,
        "priority":      "High",
        "sentiment":     "angry",
        "status":        "Open",
        "admin_notes":   "",
    },
    {
        "user_email":    "priya.sharma@example.com",
        "description":   "Someone hacked into my Gmail account and sent a malicious link to all 380 of my contacts pretending to be me. The email said I was stranded abroad and needed money. At least 4 of my relatives sent money to the fraudster. My email password and recovery phone were also changed. I've lost access.",
        "incident_date": date(2024, 4, 20),
        "evidence_url":  "evidence_sample_010.png",
        "crime_type":    "Account Takeover",
        "ai_confidence": 92.4,
        "priority":      "High",
        "sentiment":     "distressed",
        "status":        "Open",
        "admin_notes":   "",
    },
]


# ═══════════════════════════════════════════════════════════════════════════════
#  SEEDER
# ═══════════════════════════════════════════════════════════════════════════════

def seed():
    print("=" * 68)
    print("  CyberShield — Demo Data Seeder")
    print("=" * 68)

    with app.app_context():
        db.create_all()

        # ── Users ──────────────────────────────────────────────────────────────
        print("\n► Seeding users...")
        user_map = {}
        for ud in USERS:
            existing = User.query.filter_by(email=ud["email"]).first()
            if existing:
                user_map[ud["email"]] = existing
                print(f"  [SKIP] {ud['email']}")
            else:
                u = User(name=ud["name"], email=ud["email"],
                         phone=ud["phone"], password=hash_password(ud["password"]))
                db.session.add(u)
                db.session.flush()
                user_map[ud["email"]] = u
                print(f"  [ADD]  {ud['name']} — {ud['email']}")
        db.session.commit()

        # ── Cases ──────────────────────────────────────────────────────────────
        print("\n► Seeding case records...")
        case_map = {}
        for cd in CASES:
            existing = Case.query.filter_by(case_number=cd["case_number"]).first()
            if existing:
                case_map[cd["case_number"]] = existing
                print(f"  [SKIP] {cd['case_number']}")
            else:
                c = Case(
                    case_number=cd["case_number"], title=cd["title"],
                    description=cd["description"], crime_type=cd["crime_type"],
                    status=cd["status"], location=cd["location"],
                    officer_assigned=cd["officer_assigned"],
                )
                db.session.add(c)
                db.session.flush()
                case_map[cd["case_number"]] = c
                print(f"  [ADD]  {cd['case_number']} — {cd['title'][:50]}")
        db.session.commit()

        # ── Criminals ──────────────────────────────────────────────────────────
        print("\n► Seeding criminals...")
        for crd in CRIMINALS:
            existing = Criminal.query.filter_by(
                name=crd["name"], phone_number=crd["phone_number"]).first()
            if existing:
                print(f"  [SKIP] {crd['name']}")
                continue
            cr = Criminal(
                name=crd["name"], phone_number=crd["phone_number"],
                address=crd["address"], crime_type=crd["crime_type"],
                status=crd["status"], dob=crd["dob"],
                gender=crd["gender"], photo_filename=None,
            )
            for cn in crd["cases"]:
                if cn in case_map:
                    cr.cases.append(case_map[cn])
            db.session.add(cr)
            print(f"  [ADD]  {crd['name']} | {crd['crime_type']} | {crd['status']}")
        db.session.commit()

        # ── Complaints ─────────────────────────────────────────────────────────
        print("\n► Seeding complaints...")
        existing_count = Complaint.query.count()
        added = 0
        for i, comp in enumerate(COMPLAINTS):
            user = user_map.get(comp["user_email"])
            if not user:
                print(f"  [WARN] User {comp['user_email']} not found, skipping.")
                continue
            case_id = f"CC-{1000 + existing_count + added + 1}"
            complaint = Complaint(
                case_id=case_id,
                user_id=user.id,
                description=comp["description"],
                incident_date=comp["incident_date"],
                evidence_url=comp["evidence_url"],    # filename only
                crime_type=comp["crime_type"],
                ai_confidence=comp["ai_confidence"],
                priority=comp["priority"],
                sentiment=comp["sentiment"],
                status=comp["status"],
                admin_notes=comp.get("admin_notes",""),
                filed_date=datetime.utcnow() - timedelta(days=60 - i * 5),
            )
            db.session.add(complaint)
            added += 1
            status_icon = "✅" if comp["status"] == "Resolved" else "🔵" if comp["status"] == "In Review" else "🔴"
            print(f"  [ADD]  {case_id} | {comp['crime_type'][:30]:<30} | {comp['priority']:<8} | {status_icon} {comp['status']}")
        db.session.commit()

        # ── Summary ────────────────────────────────────────────────────────────
        print("\n" + "=" * 68)
        print("  ✅ Seeding Complete!")
        print("=" * 68)
        print(f"  Users       : {User.query.count()}")
        print(f"  Admins      : {Admin.query.count()}")
        print(f"  Case Records: {Case.query.count()}")
        print(f"  Criminals   : {Criminal.query.count()}")
        print(f"  Complaints  : {Complaint.query.count()}")
        print("=" * 68)

        print("\n  🔐 LOGIN CREDENTIALS")
        print("-" * 68)
        print(f"  ADMIN  → admin@cybercrime.gov          password: Admin@123")
        print("-" * 68)
        for ud in USERS:
            print(f"  USER   → {ud['email']:<38} password: {ud['password']}")
        print("=" * 68)

        print("\n  📋 COMPLAINT CASE IDs (use these in Track Complaint)")
        print("-" * 68)
        complaints = Complaint.query.order_by(Complaint.filed_date).all()
        for c in complaints:
            user = User.query.get(c.user_id)
            print(f"  {c.case_id:<10} | {c.crime_type:<30} | {c.status:<15} | {user.name if user else ''}")
        print("=" * 68)

        print("\n  🦹 CRIMINALS IN DATABASE")
        print("-" * 68)
        for cr in Criminal.query.all():
            print(f"  {cr.name:<20} | {cr.crime_type:<25} | {cr.status:<12} | Cases: {', '.join([c.case_number for c in cr.cases])}")
        print("=" * 68)

if __name__ == '__main__':
    seed()