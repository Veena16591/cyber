# CyberShield — AI-Based Cyber Crime Complaints & Monitoring System

A full-stack Python Flask web application for filing, tracking and managing cyber crime complaints, powered by NLP/TF-IDF AI classification.

---

## Features

### Citizen Portal
- **Register & Login** — Secure account creation with SHA-256 password hashing
- **File Complaint** — Describe incident; AI classifies it live in the browser
- **My Dashboard** — View all personal complaints with status and AI results
- **Track Complaint** — Real-time tracking by Case ID with full timeline
- **Email Notifications** — Automatic email on filing and on status updates

### Admin Portal
- **Admin Dashboard** — Stats cards + Chart.js graphs (crime types, statuses, priorities)
- **All Cases** — Filter by status, priority, crime type; search by case ID / name
- **Case Detail** — Full complaint view, AI analysis, similar cases, officer notes
- **Update Status** — Change status and add notes; citizen notified via email

### AI Engine
- **TF-IDF + Multinomial Naive Bayes** — Trained on 80 labelled complaint samples
- **8 Crime Categories**: Phishing, Financial Fraud, Hacking, Cyberstalking, Online Shopping Fraud, Social Media Fraud, Identity Theft, Cryptocurrency Fraud
- **Confidence Score** — Per-prediction probability
- **Priority Detection** — Keyword-based High/Medium/Low assignment
- **Sentiment Analysis** — Distressed / Angry / Neutral
- **Live AJAX Classification** — Results appear as user types the complaint

---

## Tech Stack

| Layer      | Technology                         |
|------------|------------------------------------|
| Backend    | Python 3.10+, Flask 3.0            |
| Database   | MySQL 8.x                          |
| AI/ML      | scikit-learn, TF-IDF, Naive Bayes  |
| Frontend   | Bootstrap 5.3, Bootstrap Icons     |
| Charts     | Chart.js 4.4                       |
| Email      | Flask-Mail (Gmail SMTP)            |
| Auth       | Session-based, SHA-256 passwords   |

---

## Setup Instructions

### 1. Clone / Extract the project

```bash
cd cybercrime_system
```

### 2. Create a virtual environment

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> **Note for Windows:** If `mysqlclient` fails, install it via:
> `pip install mysqlclient‑2.2.0‑cp311‑cp311‑win_amd64.whl` (download from Gohlke's repo)

### 4. Setup MySQL database

```bash
mysql -u root -p < database_setup.sql
```

This creates the `cybercrime_db` database, all tables, a default admin and demo user, and 5 sample complaints.

### 5. Configure the app

Edit `app.py` and update:
```python
app.config['MYSQL_PASSWORD'] = 'your_mysql_password'
app.config['MAIL_USERNAME']  = 'your_gmail@gmail.com'
app.config['MAIL_PASSWORD']  = 'your_gmail_app_password'
```

> To get a Gmail App Password: Google Account → Security → 2-Step Verification → App passwords

### 6. Train the AI model

```bash
python train_model.py
```

This trains the TF-IDF + Naive Bayes model and saves it to `ml_model/model.pkl`.
The app also works without training (uses keyword rules as fallback).

### 7. Run the application

```bash
python app.py
```

Visit: **http://127.0.0.1:5000**

---

## Default Credentials

| Role  | Email                      | Password  |
|-------|----------------------------|-----------|
| Admin | admin@cybercrime.gov       | Admin@123 |
| User  | demo@example.com           | User@123  |

---

## Project Structure

```
cybercrime_system/
├── app.py                    # Main Flask application
├── train_model.py            # AI model training script
├── requirements.txt
├── database_setup.sql        # MySQL schema + seed data
├── README.md
├── ml_model/
│   ├── __init__.py
│   ├── classifier.py         # Prediction logic
│   └── model.pkl             # Generated after training
└── templates/
    ├── base.html             # Base layout (navbar, footer)
    ├── home.html             # Landing page
    ├── register.html
    ├── login.html
    ├── admin_login.html
    ├── user_dashboard.html
    ├── file_complaint.html   # With live AI classification
    ├── track.html
    ├── admin_dashboard.html  # Charts + stats
    ├── admin_cases.html      # Filter + search
    └── admin_case_detail.html
```

---

## AI Model Details

- **Algorithm:** Multinomial Naive Bayes
- **Features:** TF-IDF (unigrams + bigrams, max 5000 features)
- **Training samples:** 80 (10 per class)
- **Classes:** 8 crime categories
- **Fallback:** Keyword matching when model.pkl not found

To retrain with more data, add samples to `TRAINING_DATA` in `train_model.py` and re-run.

---

## Helpline

National Cyber Crime Helpline: **1930**
