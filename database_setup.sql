-- ═══════════════════════════════════════════════════════════
--  CyberShield — Cyber Crime Complaints & Monitoring System
--  Database Setup Script
--  Run: mysql -u root -p < database_setup.sql
-- ═══════════════════════════════════════════════════════════

CREATE DATABASE IF NOT EXISTS cybercrime_db;
USE cybercrime_db;

-- ── Users (Citizens) ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(100)  NOT NULL,
    email        VARCHAR(150)  NOT NULL UNIQUE,
    phone        VARCHAR(15),
    password     VARCHAR(255)  NOT NULL,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── Admins ───────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS admins (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(100)  NOT NULL,
    email        VARCHAR(150)  NOT NULL UNIQUE,
    password     VARCHAR(255)  NOT NULL,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── Complaints ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS complaints (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    case_id       VARCHAR(20)   NOT NULL UNIQUE,
    user_id       INT           NOT NULL,
    description   TEXT          NOT NULL,
    incident_date DATE,
    evidence_url  VARCHAR(500),
    crime_type    VARCHAR(100),
    ai_confidence DECIMAL(5,2)  DEFAULT 0,
    priority      ENUM('High','Medium','Low') DEFAULT 'Low',
    sentiment     VARCHAR(50)   DEFAULT 'neutral',
    status        ENUM('Open','In Review','Resolved','Rejected') DEFAULT 'Open',
    admin_notes   TEXT,
    filed_date    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- ── Seed: Default Admin ──────────────────────────────────────
-- Password: Admin@123  (SHA-256 hashed)
INSERT IGNORE INTO admins (name, email, password) VALUES
('Super Admin', 'admin@cybercrime.gov',
 SHA2('Admin@123', 256));

-- ── Seed: Demo User ──────────────────────────────────────────
-- Password: User@123
INSERT IGNORE INTO users (name, email, phone, password) VALUES
('Demo User', 'demo@example.com', '9876543210',
 SHA2('User@123', 256));

-- ── Seed: Sample Complaints ──────────────────────────────────
INSERT IGNORE INTO complaints
  (case_id, user_id, description, incident_date, crime_type, ai_confidence, priority, sentiment, status, filed_date)
VALUES
('CC-1001', 1,
 'I received a fake SBI email asking me to click a link and enter my OTP. I lost ₹45,000.',
 '2025-03-10', 'Phishing', 91.5, 'High', 'distressed', 'Open',       '2025-03-10 09:00:00'),
('CC-1002', 1,
 'Someone gained unauthorized access to my Gmail account and sent spam to all contacts.',
 '2025-03-15', 'Hacking',  87.2, 'Medium', 'angry',     'In Review', '2025-03-15 11:30:00'),
('CC-1003', 1,
 'Ordered a laptop on a fake ecommerce site. Paid ₹32,000. Product never delivered.',
 '2025-03-20', 'Online Shopping Fraud', 88.0, 'Medium', 'angry', 'Resolved', '2025-03-20 14:00:00'),
('CC-1004', 1,
 'Receiving continuous threatening messages and morphed photos on WhatsApp from unknown number.',
 '2025-03-22', 'Cyberstalking', 85.5, 'High', 'distressed', 'Open', '2025-03-22 16:00:00'),
('CC-1005', 1,
 'Lost ₹1.5 lakhs in a fake crypto investment scheme promising 40% monthly returns.',
 '2025-03-24', 'Cryptocurrency Fraud', 92.0, 'High', 'distressed', 'In Review', '2025-03-24 10:00:00');

SELECT 'Database setup complete!' AS Status;
SELECT 'Admin Login  → admin@cybercrime.gov / Admin@123' AS Credentials;
SELECT 'User  Login  → demo@example.com / User@123'      AS Credentials;
