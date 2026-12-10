"""Transparent keyword-based demo triage. Not a medical device or diagnosis."""
import re

DEPARTMENT_RULES = {
 'Cardiology': ['chest discomfort', 'palpitations', 'heart', 'blood pressure', 'bp', 'seena dard'],
 'Neurology': ['headache', 'sar dard', 'migraine', 'dizziness', 'chakkar', 'numbness'],
 'Dermatology': ['rash', 'itching', 'acne', 'skin', 'khujli', 'pimples'],
 'Gastroenterology': ['stomach pain', 'pait dard', 'vomiting', 'nausea', 'diarrhea', 'acidity'],
 'Pulmonology (Lungs)': ['cough', 'khansi', 'asthma', 'wheezing', 'lungs'],
 'ENT (Ear, Nose, Throat)': ['sore throat', 'gala', 'ear pain', 'kaan', 'sinus', 'hearing'],
 'Ophthalmology (Eye)': ['eye pain', 'blurred vision', 'red eye', 'aankh', 'vision'],
 'Orthopedics': ['joint pain', 'back pain', 'fracture', 'knee', 'bone', 'kamar dard'],
 'Gynecology': ['pregnancy', 'period', 'menstrual', 'pcos'],
 'Urology': ['urine', 'kidney stone', 'burning urination', 'prostate'],
 'Endocrinology': ['diabetes', 'sugar', 'thyroid'],
 'Psychiatry': ['anxiety', 'depression', 'stress', 'panic', 'insomnia'],
 'Pediatrics': ['child', 'baby', 'bacha', 'infant', 'toddler', 'vaccination'],
 'General Medicine': ['fever', 'bukhar', 'cold', 'flu', 'weakness', 'fatigue', 'body ache']}

# Conservative warning triggers. A negative statement must not trigger by itself.
RED_FLAGS = [
 r'\b(unconscious|not responding|behosh)\b', r'\b(cannot breathe|can.t breathe|difficulty breathing|saans nahi aa rahi)\b',
 r'\b(severe bleeding|bleeding heavily)\b', r'\b(face droop|slurred speech|sudden weakness)\b',
 r'\b(seizure|convulsion)\b', r'\b(overdose|poisoning|suicidal|suicide attempt)\b',
 r'\b(coughing blood|vomiting blood)\b', r'\b(severe chest pain|crushing chest pain)\b'
]
NEGATION = re.compile(r'\b(no|not|never|without|nahi|nahin)\b', re.I)

def assess_symptoms(description: str) -> dict:
    text = re.sub(r'\s+', ' ', (description or '').lower()).strip()
    if not text:
        return {'urgency':'UNCERTAIN','department':None,'message':'Please describe the main concern.'}
    # Avoid a simple negated phrase being treated as a present red flag.
    for pattern in RED_FLAGS:
        for match in re.finditer(pattern, text):
            prefix = text[max(0, match.start()-24):match.start()]
            if not NEGATION.search(prefix):
                return {'urgency':'EMERGENCY_WARNING','department':'Emergency Department',
                        'message':'Possible emergency warning sign. Contact local emergency services or go to the nearest emergency department now. Do not wait for an appointment.'}
    scores = {}
    for department, keywords in DEPARTMENT_RULES.items():
        score = sum(1 for keyword in keywords if keyword in text)
        if score:
            scores[department] = score
    if not scores:
        return {'urgency':'UNCERTAIN','department':'General Medicine / Professional Assessment',
                'message':'I cannot confidently suggest a department. Please contact a qualified healthcare professional.'}
    department = max(scores, key=scores.get)
    return {'urgency':'ASSESSMENT_NEEDED','department':department,
            'message':'This is only a basic keyword-based routing suggestion, not a diagnosis or clinical triage. A qualified clinician must assess symptoms.'}
