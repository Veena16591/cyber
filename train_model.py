"""
train_model.py - Run once: python train_model.py
"""
import pickle, os
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

TRAINING_DATA = [
    # Phishing
    ("I received a fake email from SBI asking me to click a link and enter my OTP", "Phishing"),
    ("Got a suspicious email from HDFC bank saying my account will be blocked", "Phishing"),
    ("Someone sent me a phishing link that looked exactly like my bank's website", "Phishing"),
    ("Fake email from income tax department asking me to verify PAN card details", "Phishing"),
    ("Received SMS with link claiming my UPI account will be suspended", "Phishing"),
    ("Fake job offer email asking for personal details and bank account number", "Phishing"),
    ("Email from fake government portal asking to submit Aadhar and bank details", "Phishing"),
    ("Got a smishing message asking me to click link to update KYC immediately", "Phishing"),
    ("Received fake RBI email saying my account has suspicious activity", "Phishing"),
    ("Spoofed email from PayPal asking to verify account or it will be suspended", "Phishing"),

    # Financial Fraud
    ("I transferred money to a fraud account and lost Rs 50000", "Financial Fraud"),
    ("Someone accessed my bank account and made unauthorized transactions", "Financial Fraud"),
    ("UPI fraud - someone sent me a collect request and I accepted by mistake", "Financial Fraud"),
    ("I was promised high returns on investment but it was a ponzi scheme", "Financial Fraud"),
    ("An amount of Rs 84000 was debited from my account without my knowledge", "Financial Fraud"),
    ("Money was deducted from my account via GPay without my permission", "Financial Fraud"),
    ("Lost 2 lakhs in an online investment scam promising 40 percent monthly returns", "Financial Fraud"),
    ("Someone stole my credit card details and made purchases worth 30000", "Financial Fraud"),
    ("Fake customer care number tricked me into sharing OTP and debited my account", "Financial Fraud"),
    ("Received a call posing as bank officer and they drained my savings account", "Financial Fraud"),

    # Honey Trap
    ("An attractive woman contacted me online and after gaining my trust she blackmailed me with intimate videos", "Honey Trap"),
    ("I was honey trapped on video call and now someone is threatening to send my nude video to my family", "Honey Trap"),
    ("Met a woman on Facebook who seduced me into sharing intimate photos and now demanding money", "Honey Trap"),
    ("Someone called me on WhatsApp video and recorded me in a compromising position and is now extorting money", "Honey Trap"),
    ("A fake woman profile on Instagram got me into sending my private photos and now blackmailing me", "Honey Trap"),
    ("I was sextorted by someone who pretended to be a girl on dating app and recorded our video call", "Honey Trap"),
    ("Sexual blackmail - fake lover got intimate content and threatening to post publicly unless I pay", "Honey Trap"),
    ("I fell into a honey trap, sent money and now they have my compromising photos and want more money", "Honey Trap"),
    ("A person on Telegram posed as a model and got me to share intimate content and is now extorting", "Honey Trap"),
    ("Romantic trap - a girl I met online sent me intimate photos and asked for same, now using them to blackmail", "Honey Trap"),

    # Hacking
    ("My email account was hacked and all my contacts were spammed", "Hacking"),
    ("Someone gained unauthorized access to my company server using brute force", "Hacking"),
    ("Ransomware attack on my computer, all files encrypted and ransom demanded", "Hacking"),
    ("Malware was installed on my laptop through a fake software download", "Hacking"),
    ("SQL injection attack on my website's database", "Hacking"),
    ("Keylogger detected on my system, all passwords may be stolen", "Hacking"),
    ("Data breach at my company exposed customer information", "Hacking"),
    ("Someone hacked my phone remotely and is accessing my files", "Hacking"),
    ("My wifi router was compromised and someone is accessing my network", "Hacking"),
    ("DDoS attack on my website is making it unreachable for customers", "Hacking"),

    # Cyberstalking
    ("Someone is continuously sending threatening messages to me on WhatsApp", "Cyberstalking"),
    ("A person is stalking me online and created fake profiles using my photos", "Cyberstalking"),
    ("Someone morphed my photos and is using them to blackmail me", "Cyberstalking"),
    ("Ex-partner is harassing me online and sending threats", "Cyberstalking"),
    ("Anonymous person sending obscene messages and threatening to post my photos", "Cyberstalking"),
    ("Received death threats via email from unknown person", "Cyberstalking"),
    ("Being harassed on Twitter by a group of accounts posting false information about me", "Cyberstalking"),
    ("Someone created a fake Instagram account in my name and posting objectionable content", "Cyberstalking"),
    ("I am being cyberbullied in an online gaming group with abusive language", "Cyberstalking"),
    ("Receiving threatening phone calls and messages every day from unknown number", "Cyberstalking"),

    # Online Shopping Fraud
    ("I ordered a product on OLX and paid advance but the seller disappeared", "Online Shopping Fraud"),
    ("Received a fake product on Flipkart and the seller is not responding", "Online Shopping Fraud"),
    ("Amazon order never delivered but tracking shows delivered", "Online Shopping Fraud"),
    ("Paid for second-hand bike on OLX, never received the vehicle", "Online Shopping Fraud"),
    ("Fake ecommerce website took my money and never delivered the product", "Online Shopping Fraud"),
    ("Seller on Meesho sent empty box instead of the ordered phone", "Online Shopping Fraud"),
    ("Counterfeit branded goods sold at original price on marketplace", "Online Shopping Fraud"),
    ("Paid full amount for laptop online, product was of poor quality and refund denied", "Online Shopping Fraud"),
    ("Fell victim to a fake discount shopping website that never delivered", "Online Shopping Fraud"),
    ("Online seller sent defective product and refuses to give refund", "Online Shopping Fraud"),

    # Social Media Fraud
    ("Someone created a fake Facebook account with my name and photos", "Social Media Fraud"),
    ("My Instagram account was hacked and the hacker is demanding money", "Social Media Fraud"),
    ("Fake profile on matrimonial site using my photos to cheat others", "Social Media Fraud"),
    ("Someone is impersonating me on Twitter to spread false information", "Social Media Fraud"),
    ("Received fraud message on WhatsApp from someone pretending to be my relative in emergency", "Social Media Fraud"),
    ("Fake Facebook lottery scam asking me to pay fees to claim prize", "Social Media Fraud"),
    ("Someone is using my photos to create fake dating profiles", "Social Media Fraud"),
    ("My Telegram account was hacked and contacts are receiving fraud messages", "Social Media Fraud"),
    ("A fake Instagram page is selling products using my business name", "Social Media Fraud"),
    ("Someone made a fake YouTube channel pretending to be me", "Social Media Fraud"),

    # Identity Theft
    ("Someone took a loan in my name using forged documents", "Identity Theft"),
    ("My Aadhar card details were misused to get a SIM card", "Identity Theft"),
    ("Someone stole my personal documents and is using my identity", "Identity Theft"),
    ("Found out someone applied for credit card in my name without my knowledge", "Identity Theft"),
    ("My PAN card was used to file fraudulent income tax returns", "Identity Theft"),
    ("SIM swap fraud - someone got a duplicate SIM of my number and accessed my bank", "Identity Theft"),
    ("My KYC documents were stolen and used to open multiple bank accounts", "Identity Theft"),
    ("Someone is impersonating me using my forged ID to commit crimes", "Identity Theft"),
    ("My personal data was sold and used for identity fraud", "Identity Theft"),
    ("Discovered someone opened utility connections using my documents without permission", "Identity Theft"),

    # Cryptocurrency Fraud
    ("I lost all my savings in a fake bitcoin investment scheme", "Cryptocurrency Fraud"),
    ("Someone promised huge returns on crypto and disappeared with my money", "Cryptocurrency Fraud"),
    ("Fake NFT marketplace scammed me out of 3 ETH", "Cryptocurrency Fraud"),
    ("Ponzi scheme based on cryptocurrency collapsed and I lost everything", "Cryptocurrency Fraud"),
    ("Fake DeFi platform took my tokens and shut down", "Cryptocurrency Fraud"),
    ("Someone convinced me to invest in a fake crypto mining scheme", "Cryptocurrency Fraud"),
    ("Lost money to a rug pull scam on a new cryptocurrency token", "Cryptocurrency Fraud"),
    ("Fake Binance representative convinced me to transfer crypto to their wallet", "Cryptocurrency Fraud"),
    ("Romance scammer convinced me to invest in her fake crypto platform", "Cryptocurrency Fraud"),
    ("Paid for crypto signals service that turned out to be a scam", "Cryptocurrency Fraud"),

    # Romance Fraud
    ("I met someone on a dating app who claimed to be a foreign military officer and asked me to send money", "Romance Fraud"),
    ("Person on Tinder said they were in love with me and then asked for gift cards", "Romance Fraud"),
    ("Online romance turned out to be a scam, they never video called and kept asking for money", "Romance Fraud"),
    ("I sent money abroad to someone I met online who claimed to be stranded", "Romance Fraud"),
    ("Dating app match asked me to invest in their crypto business and I lost my savings", "Romance Fraud"),
    ("Someone on matrimonial site pretended to be a doctor abroad and scammed me", "Romance Fraud"),
    ("I fell in love with someone online, we never met, and they took money for visa and disappeared", "Romance Fraud"),
    ("Fake long distance relationship turned out to be romance fraud", "Romance Fraud"),
    ("Person claimed to be NRI widower, we talked for months and then they asked for emergency money", "Romance Fraud"),
    ("Online girlfriend I never met in person kept asking for money for medical emergencies", "Romance Fraud"),

    # Child Exploitation
    ("My child received inappropriate sexual messages from an adult online", "Child Exploitation"),
    ("Someone is grooming my minor child through online games", "Child Exploitation"),
    ("Received report that my child's photos are being misused online", "Child Exploitation"),
    ("Unknown adult is sending sexual content to my 14 year old child", "Child Exploitation"),
    ("My underage daughter was contacted by an adult pretending to be a teenager", "Child Exploitation"),
    ("Found child exploitation material being shared in an online group", "Child Exploitation"),
    ("Minor was exploited and photos shared in Telegram group", "Child Exploitation"),
    ("Someone is blackmailing my child with intimate photos", "Child Exploitation"),
    ("Child was manipulated into sending inappropriate photos to unknown adult", "Child Exploitation"),
    ("Discovered my minor son was contacted by an adult for sexual purposes online", "Child Exploitation"),
]

texts  = [t for t, _ in TRAINING_DATA]
labels = [l for _, l in TRAINING_DATA]

X_train, X_test, y_train, y_test = train_test_split(texts, labels, test_size=0.2, random_state=42, stratify=None)

vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=3000, sublinear_tf=True)
model = MultinomialNB(alpha=0.3)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec  = vectorizer.transform(X_test)
model.fit(X_train_vec, y_train)

print("=== Model Evaluation ===")
y_pred = model.predict(X_test_vec)
print(classification_report(y_test, y_pred, zero_division=0))

MODEL_PATH = os.path.join('ml_model', 'model.pkl')
os.makedirs('ml_model', exist_ok=True)
with open(MODEL_PATH, 'wb') as f:
    pickle.dump({'model': model, 'vectorizer': vectorizer}, f)

print(f"\nModel saved to {MODEL_PATH}")
print("Classes:", model.classes_.tolist())
