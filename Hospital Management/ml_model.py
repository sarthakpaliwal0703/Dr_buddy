# ml_model.py - Improved Version with Real Doctors
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
import os

# Better Training Data
symptoms_data = [
    # General Physician
    ("fever cough cold headache bodyache sore throat weakness viral", "General Physician"),
    ("mild fever seasonal flu runny nose", "General Physician"),

    # Cardiologist
    ("chest pain breathing difficulty palpitations high bp heart pain", "Cardiologist"),

    # Neurologist
    ("severe headache migraine dizziness vomiting numbness seizure", "Neurologist"),

    # Orthopedist
    ("joint pain knee pain back pain shoulder pain swelling fracture", "Orthopedist"),

    # Gynecologist
    ("pcos menstrual problem irregular periods pregnancy delivery womens issue period pain", "Gynecologist"),

    # Pediatrician
    ("child fever cough cold vaccination baby health", "Pediatrician"),

    # Dermatologist
    ("skin rash itching allergy pimples eczema", "Dermatologist"),

    # Gastroenterologist
    ("stomach pain acidity gas vomiting ulcer liver problem", "Gastroenterologist"),

    # Endocrinologist
    ("high sugar diabetes thyroid hormonal imbalance", "Endocrinologist"),

    # Ophthalmologist
    ("eye pain redness blur vision", "Ophthalmologist"),

    # Dentist (Added)
    ("tooth pain sensitivity to hot cold bleeding gums bad breath", "Dentist")
]

# Create DataFrame
df = pd.DataFrame(symptoms_data, columns=['symptoms', 'doctor'])

# Train Model
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(df['symptoms'])
y = df['doctor']

model = MultinomialNB()
model.fit(X, y)

# Save Model
os.makedirs('models', exist_ok=True)

with open('models/ml_doctor_model.pkl', 'wb') as f:
    pickle.dump(model, f)

with open('models/vectorizer.pkl', 'wb') as f:
    pickle.dump(vectorizer, f)

print("✅ ML Model Successfully Trained!")
print(f"Total Training Patterns: {len(df)}")
print("Available Specialties:", sorted(df['doctor'].unique()))