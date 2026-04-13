"""
train_model.py  —  Run once to train and save the TF-IDF + Naive Bayes model.
Usage:  python train_model.py
"""
import pickle, os
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# ── Training data ─────────────────────────────────────────────────────────────
TRAINING_DATA = [
    # Phishing
    ("I received a fake email from SBI asking me to click a link and enter my OTP", "Phishing"),
    ("Got a suspicious email from HDFC bank saying my account will be blocked", "Phishing"),
    ("Someone sent me a phishing link that looked exactly like my bank's website", "Phishing"),
    ("I received an email saying I won a lottery and need to click a link to claim", "Phishing"),
    ("Fake email from income tax department asking me to verify PAN card details", "Phishing"),
    ("Got email from PayPal asking me to login via a suspicious link", "Phishing"),
    ("Someone tried to phish my credentials using a fake ICICI bank page", "Phishing"),
    ("Received SMS with link claiming my UPI account will be suspended", "Phishing"),
    ("Fake job offer email asking for personal details and bank account number", "Phishing"),
    ("Email from fake government portal asking to submit Aadhar and bank details", "Phishing"),

    # Financial Fraud
    ("I transferred money to a fraud account and lost ₹50,000", "Financial Fraud"),
    ("Someone accessed my bank account and made unauthorized transactions", "Financial Fraud"),
    ("UPI fraud - someone sent me a collect request and I accepted by mistake", "Financial Fraud"),
    ("I was promised high returns on investment but it was a ponzi scheme", "Financial Fraud"),
    ("An amount of Rs 84000 was debited from my account without my knowledge", "Financial Fraud"),
    ("Received a call from fake bank officer who took my card details", "Financial Fraud"),
    ("Money was deducted from my account via GPay without my permission", "Financial Fraud"),
    ("Lost 2 lakhs in an online investment scam promising 40% monthly returns", "Financial Fraud"),
    ("Someone stole my credit card details and made purchases worth 30000", "Financial Fraud"),
    ("Fake customer care number tricked me into sharing OTP and debited my account", "Financial Fraud"),

    # Hacking
    ("My email account was hacked and all my contacts were spammed", "Hacking"),
    ("Someone gained unauthorized access to my company server using brute force", "Hacking"),
    ("Ransomware attack on my computer, all files encrypted and ransom demanded", "Hacking"),
    ("My social media account was hacked and someone is posting as me", "Hacking"),
    ("Malware was installed on my laptop through a fake software download", "Hacking"),
    ("SQL injection attack on my website's database", "Hacking"),
    ("My wifi router was compromised and someone is accessing my network", "Hacking"),
    ("Keylogger detected on my system, all passwords may be stolen", "Hacking"),
    ("Data breach at my company exposed customer information", "Hacking"),
    ("Someone hacked my phone remotely and is accessing my files", "Hacking"),

    # Cyberstalking
    ("Someone is continuously sending threatening messages to me on WhatsApp", "Cyberstalking"),
    ("A person is stalking me online and created fake profiles using my photos", "Cyberstalking"),
    ("I am receiving abusive messages from unknown numbers on social media", "Cyberstalking"),
    ("Someone morphed my photos and is using them to blackmail me", "Cyberstalking"),
    ("Ex-partner is harassing me online and sending threats", "Cyberstalking"),
    ("Anonymous person sending obscene messages and threatening to post my photos", "Cyberstalking"),
    ("Cyberbullying in an online gaming group targeting me with abusive language", "Cyberstalking"),
    ("Received death threats via email from unknown person", "Cyberstalking"),
    ("Someone created a fake Instagram account in my name and posting objectionable content", "Cyberstalking"),
    ("Being harassed on Twitter by a group of accounts posting false information about me", "Cyberstalking"),

    # Online Shopping Fraud
    ("I ordered a product on OLX and paid advance but the seller disappeared", "Online Shopping Fraud"),
    ("Received a fake product on Flipkart and the seller is not responding", "Online Shopping Fraud"),
    ("Amazon order never delivered but tracking shows delivered", "Online Shopping Fraud"),
    ("Paid for second-hand bike on OLX, never received the vehicle", "Online Shopping Fraud"),
    ("Fake ecommerce website took my money and never delivered the product", "Online Shopping Fraud"),
    ("Seller on Meesho sent empty box instead of the ordered phone", "Online Shopping Fraud"),
    ("Counterfeit branded goods sold at original price on marketplace", "Online Shopping Fraud"),
    ("No refund given for defective product after multiple complaints", "Online Shopping Fraud"),
    ("Paid full amount for laptop online, product was of poor quality and refund denied", "Online Shopping Fraud"),
    ("Fell victim to a fake discount shopping website that never delivered", "Online Shopping Fraud"),

    # Social Media Fraud
    ("Someone created a fake Facebook account with my name and photos", "Social Media Fraud"),
    ("My Instagram account was hacked and the hacker is demanding money", "Social Media Fraud"),
    ("Fake profile on matrimonial site using my photos", "Social Media Fraud"),
    ("Someone is impersonating me on Twitter to spread false information", "Social Media Fraud"),
    ("Received fraud message on WhatsApp from someone pretending to be my relative", "Social Media Fraud"),
    ("Fake YouTube channel using my content without permission", "Social Media Fraud"),
    ("Romance scam on Facebook - person gained trust then asked for money", "Social Media Fraud"),
    ("WhatsApp group admin is sharing my personal information without consent", "Social Media Fraud"),
    ("Someone hacked my Telegram and is messaging my contacts for money", "Social Media Fraud"),
    ("Fraud charity page on Facebook collecting donations that never reach victims", "Social Media Fraud"),

    # Identity Theft
    ("Someone used my Aadhar card to open a bank account without my knowledge", "Identity Theft"),
    ("Fraudster applied for loan using my PAN card details", "Identity Theft"),
    ("My KYC documents were misused to get a SIM card", "Identity Theft"),
    ("Someone impersonating me using forged documents for property fraud", "Identity Theft"),
    ("Personal data stolen from a data breach was used to apply for credit card", "Identity Theft"),
    ("Fake driving license made using my photo and details", "Identity Theft"),
    ("Someone used my identity to register a company fraudulently", "Identity Theft"),
    ("GST fraud using my PAN without my knowledge", "Identity Theft"),
    ("Health insurance fraud claimed using my Aadhar and medical records", "Identity Theft"),
    ("My voter ID was used to cast fake votes in local elections", "Identity Theft"),

    # Cryptocurrency Fraud
    ("Lost bitcoin in a fake crypto investment scheme promising guaranteed returns", "Cryptocurrency Fraud"),
    ("Crypto wallet hacked and all funds transferred out", "Cryptocurrency Fraud"),
    ("Fake NFT marketplace took my money and disappeared", "Cryptocurrency Fraud"),
    ("Ponzi scheme in the name of crypto mining defrauded me of 5 lakhs", "Cryptocurrency Fraud"),
    ("Someone tricked me into sending Ethereum to a fraudulent DeFi platform", "Cryptocurrency Fraud"),
    ("Fake crypto exchange disappeared overnight with my 3 lakh investment", "Cryptocurrency Fraud"),
    ("Rug pull scam on a new token that promised 100x returns", "Cryptocurrency Fraud"),
    ("Fake airdrop scam connected my wallet and drained all assets", "Cryptocurrency Fraud"),
    ("Scammer posed as crypto advisor and recommended fraudulent coins", "Cryptocurrency Fraud"),
    ("Lost money in pump and dump crypto scheme on Telegram group", "Cryptocurrency Fraud"),
]

def train():
    texts  = [t for t, _ in TRAINING_DATA]
    labels = [l for _, l in TRAINING_DATA]

    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=5000,
        stop_words='english',
        sublinear_tf=True
    )
    model = MultinomialNB(alpha=0.1)

    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec  = vectorizer.transform(X_test)
    model.fit(X_train_vec, y_train)

    print("=== Classification Report ===")
    print(classification_report(y_test, model.predict(X_test_vec)))

    model_path = os.path.join('ml_model', 'model.pkl')
    with open(model_path, 'wb') as f:
        pickle.dump({'model': model, 'vectorizer': vectorizer}, f)
    print(f"\nModel saved to {model_path}")
    print("Training complete!")

if __name__ == '__main__':
    train()
