"""
CyberShield AI Classifier
Uses TF-IDF + Multinomial Naive Bayes for crime type classification.
Run train_model.py once to generate the model file, then this module loads it.
"""
import os, pickle, re
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model.pkl')

# ── Fallback keyword rules (used before model is trained) ────────────────────
KEYWORD_RULES = {
    'Phishing': [
        'phishing','fake email','suspicious link','otp','bank link',
        'sbi','hdfc','icici','verify account','click here','password reset'
    ],
    'Financial Fraud': [
        'fraud','scam','money transfer','deducted','stolen','upi','gpay',
        'paytm','account debit','transaction','bank fraud','investment'
    ],
    'Hacking': [
        'hacked','hack','unauthorized access','data breach','malware',
        'ransomware','virus','keylogger','brute force','sql injection'
    ],
    'Cyberstalking': [
        'stalking','harass','threat','blackmail','morphed photo','fake profile',
        'threatening message','abuse','obscene','cyberbullying'
    ],
    'Online Shopping Fraud': [
        'olx','amazon','flipkart','product not delivered','fake seller',
        'counterfeit','refund','shopping','order','ecommerce'
    ],
    'Social Media Fraud': [
        'facebook','instagram','twitter','fake account','impersonation',
        'profile hacked','social media','whatsapp','telegram'
    ],
    'Identity Theft': [
        'identity','aadhar','pan card','documents','forged','fake id',
        'impersonating','personal details','data stolen','kyc'
    ],
    'Cryptocurrency Fraud': [
        'bitcoin','crypto','ethereum','wallet','nft','defi','blockchain',
        'mining','investment scheme','ponzi','crypto fraud'
    ],
}

PRIORITY_RULES = {
    'High':   ['large amount','lakh','crore','₹','rs.','death threat','child','minor','urgent'],
    'Medium': ['medium','several','multiple','ongoing','repeated'],
    'Low':    [],
}

SENTIMENT_KEYWORDS = {
    'distressed': ['scared','afraid','helpless','desperate','lost everything','ruined','destroyed'],
    'angry':      ['angry','furious','cheated','betrayed','robbed','fraud','lied'],
    'neutral':    [],
}

# ── Load trained model ────────────────────────────────────────────────────────
_model = None
_vectorizer = None

def _load_model():
    global _model, _vectorizer
    if _model is None and os.path.exists(MODEL_PATH):
        with open(MODEL_PATH, 'rb') as f:
            data = pickle.load(f)
            _model      = data['model']
            _vectorizer = data['vectorizer']

# ── Keyword-based fallback ────────────────────────────────────────────────────
def _keyword_classify(text):
    text_lower = text.lower()
    scores = {}
    for crime, keywords in KEYWORD_RULES.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        if score:
            scores[crime] = score
    if scores:
        best = max(scores, key=scores.get)
        conf = min(60 + scores[best] * 5, 90)
        return best, conf
    return 'Other', 45

def _get_priority(text):
    text_lower = text.lower()
    for p in ['High', 'Medium']:
        if any(kw in text_lower for kw in PRIORITY_RULES[p]):
            return p
    return 'Low'

def _get_sentiment(text):
    text_lower = text.lower()
    for s, kws in SENTIMENT_KEYWORDS.items():
        if s == 'neutral':
            continue
        if any(kw in text_lower for kw in kws):
            return s
    return 'neutral'

# ── Main prediction function ──────────────────────────────────────────────────
def predict_complaint(text):
    _load_model()

    if _model is not None:
        try:
            vec   = _vectorizer.transform([text])
            proba = _model.predict_proba(vec)[0]
            idx   = np.argmax(proba)
            crime_type = _model.classes_[idx]
            confidence = round(float(proba[idx]) * 100, 1)
        except Exception:
            crime_type, confidence = _keyword_classify(text)
    else:
        crime_type, confidence = _keyword_classify(text)

    return {
        'crime_type': crime_type,
        'confidence': confidence,
        'priority':   _get_priority(text),
        'sentiment':  _get_sentiment(text),
    }
