"""
CyberShield AI Classifier - Enhanced Version
TF-IDF + Multinomial Naive Bayes with expanded crime types and emotion detection.
"""
import os, pickle
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model.pkl')

KEYWORD_RULES = {
    'Phishing': [
        'phishing','fake email','suspicious link','otp','bank link','sbi','hdfc','icici',
        'verify account','click here','password reset','fake website','spoofed','smishing'
    ],
    'Financial Fraud': [
        'fraud','scam','money transfer','deducted','stolen','upi','gpay','paytm',
        'account debit','transaction','bank fraud','investment','lost money','amount debited',
        'refund not received','cheat','cheated me'
    ],
    'Honey Trap': [
        'honey trap','honeytrap','attractive girl','attractive woman','seduced','romantic trap',
        'fake romance','sexual blackmail','intimate photos','nude photos','compromising video',
        'sexual extortion','sextortion','video call blackmail','fake lover','love trap',
        'fell in love online','met online dating','romantic scam','sent intimate'
    ],
    'Hacking': [
        'hacked','hack','unauthorized access','data breach','malware','ransomware','virus',
        'keylogger','brute force','sql injection','remote access','trojan','ddos','exploit',
        'system compromised','my account taken over'
    ],
    'Cyberstalking': [
        'stalking','harass','threat','blackmail','morphed photo','fake profile','threatening message',
        'abuse','obscene','cyberbullying','death threat','following me online','keeps messaging',
        'won\'t leave me alone','threatening calls'
    ],
    'Online Shopping Fraud': [
        'olx','amazon','flipkart','product not delivered','fake seller','counterfeit','refund',
        'shopping','order','ecommerce','meesho','never received','empty box','duplicate product',
        'wrong item delivered','advance paid seller disappeared'
    ],
    'Social Media Fraud': [
        'facebook','instagram','twitter','fake account','impersonation','profile hacked',
        'social media','whatsapp','telegram','fake profile my name','pretending to be me',
        'spreading false','fake matrimonial'
    ],
    'Identity Theft': [
        'identity','aadhar','pan card','documents','forged','fake id','impersonating',
        'personal details','data stolen','kyc','my documents misused','someone using my identity',
        'loan taken in my name','sim swap','duplicate sim'
    ],
    'Cryptocurrency Fraud': [
        'bitcoin','crypto','ethereum','wallet','nft','defi','blockchain','mining',
        'investment scheme','ponzi','crypto fraud','token','binance','coin','digital currency'
    ],
    'Child Exploitation': [
        'child','minor','underage','abuse','exploitation','grooming','child porn',
        'inappropriate content child','sexual content minor','child safety'
    ],
    'Romance Fraud': [
        'romance','dating app','tinder','bumble','met online','long distance','fake soldier',
        'foreign national','asked for money','gift card','send money abroad','fell in love online',
        'never met in person','online relationship','pretending to be'
    ],
}

PRIORITY_RULES = {
    'High': [
        'large amount','lakh','crore','₹','rs.','death threat','child','minor','urgent',
        'suicide','self harm','threat to life','kidnap','physical harm','nude','sextortion',
        'intimate video','blackmail','morphed','exploit'
    ],
    'Medium': ['medium','several','multiple','ongoing','repeated','still happening','every day'],
    'Low': [],
}

SENTIMENT_KEYWORDS = {
    'distressed': [
        'scared','afraid','helpless','desperate','lost everything','ruined','destroyed',
        'don\'t know what to do','crying','suicidal','no hope','panic','terrified',
        'nightmare','traumatized','in shock','please help','emergency'
    ],
    'angry': [
        'angry','furious','cheated','betrayed','robbed','lied','frustrated','outraged',
        'disgusted','fed up','disgusted','this is wrong','take action','demand justice',
        'how dare','unacceptable','pathetic','ridiculous'
    ],
    'anxious': [
        'worried','nervous','anxious','stressed','cannot sleep','nightmares','fear',
        'what if','unsure','confused','don\'t know','overwhelmed'
    ],
    'shameful': [
        'embarrassed','ashamed','humiliated','shame','dignity','reputation','family will know',
        'cannot face','social stigma','people will judge','private photos','intimate'
    ],
    'neutral': [],
}

_model = None
_vectorizer = None

def _load_model():
    global _model, _vectorizer
    if _model is None and os.path.exists(MODEL_PATH):
        with open(MODEL_PATH, 'rb') as f:
            data = pickle.load(f)
            _model = data['model']
            _vectorizer = data['vectorizer']

def _keyword_classify(text):
    text_lower = text.lower()
    scores = {}
    for crime, keywords in KEYWORD_RULES.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        if score:
            scores[crime] = score
    if scores:
        best = max(scores, key=scores.get)
        conf = min(60 + scores[best] * 5, 92)
        return best, conf
    return 'Other', 40

def _get_priority(text):
    text_lower = text.lower()
    for p in ['High', 'Medium']:
        if any(kw in text_lower for kw in PRIORITY_RULES[p]):
            return p
    return 'Low'

def _get_sentiment(text):
    text_lower = text.lower()
    best_sentiment = 'neutral'
    best_count = 0
    for s, kws in SENTIMENT_KEYWORDS.items():
        if s == 'neutral':
            continue
        count = sum(1 for kw in kws if kw in text_lower)
        if count > best_count:
            best_count = count
            best_sentiment = s
    return best_sentiment

def predict_complaint(text):
    _load_model()
    if _model is not None:
        try:
            vec = _vectorizer.transform([text])
            if vec.nnz == 0:
                crime_type, confidence = _keyword_classify(text)
            else:
                proba = _model.predict_proba(vec)[0]
                idx = np.argmax(proba)
                crime_type = _model.classes_[idx]
                confidence = round(float(proba[idx]) * 100, 1)
        except Exception:
            crime_type, confidence = _keyword_classify(text)
    else:
        crime_type, confidence = _keyword_classify(text)
    return {
        'crime_type': crime_type,
        'confidence': confidence,
        'priority': _get_priority(text),
        'sentiment': _get_sentiment(text),
    }

def classify_complaint(description: str) -> dict:
    return predict_complaint(description)
