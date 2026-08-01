# -*- coding: utf-8 -*-
"""
MediCare AI — Personalized Medical Recommendation System
Flask backend: symptom-based disease prediction (ML) + AI health chatbot.
"""

import os
import re
import json
import pickle
import difflib

import numpy as np
import pandas as pd
from flask import Flask, request, render_template, jsonify

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------
# Load datasets
# ------------------------------------------------------------------
sym_des = pd.read_csv(os.path.join(BASE_DIR, "datasets", "symtoms_df.csv"))
precautions_df = pd.read_csv(os.path.join(BASE_DIR, "datasets", "precautions_df.csv"))
workout_df = pd.read_csv(os.path.join(BASE_DIR, "datasets", "workout_df.csv"))
description_df = pd.read_csv(os.path.join(BASE_DIR, "datasets", "description.csv"))
medications_df = pd.read_csv(os.path.join(BASE_DIR, "datasets", "medications.csv"))
diets_df = pd.read_csv(os.path.join(BASE_DIR, "datasets", "diets.csv"))

with open(os.path.join(BASE_DIR, "datasets", "extra_diseases.json"), encoding="utf-8") as f:
    EXTRA_DISEASES = json.load(f)

# ------------------------------------------------------------------
# Load ML model
# ------------------------------------------------------------------
svc = pickle.load(open(os.path.join(BASE_DIR, "models", "svc.pkl"), "rb"))

# ------------------------------------------------------------------
# Symptom / disease dictionaries (same encoding the model was trained on)
# ------------------------------------------------------------------
symptoms_dict = {'itching': 0, 'skin_rash': 1, 'nodal_skin_eruptions': 2, 'continuous_sneezing': 3, 'shivering': 4,
                  'chills': 5, 'joint_pain': 6, 'stomach_pain': 7, 'acidity': 8, 'ulcers_on_tongue': 9,
                  'muscle_wasting': 10, 'vomiting': 11, 'burning_micturition': 12, 'spotting_ urination': 13,
                  'fatigue': 14, 'weight_gain': 15, 'anxiety': 16, 'cold_hands_and_feets': 17, 'mood_swings': 18,
                  'weight_loss': 19, 'restlessness': 20, 'lethargy': 21, 'patches_in_throat': 22,
                  'irregular_sugar_level': 23, 'cough': 24, 'high_fever': 25, 'sunken_eyes': 26,
                  'breathlessness': 27, 'sweating': 28, 'dehydration': 29, 'indigestion': 30, 'headache': 31,
                  'yellowish_skin': 32, 'dark_urine': 33, 'nausea': 34, 'loss_of_appetite': 35,
                  'pain_behind_the_eyes': 36, 'back_pain': 37, 'constipation': 38, 'abdominal_pain': 39,
                  'diarrhoea': 40, 'mild_fever': 41, 'yellow_urine': 42, 'yellowing_of_eyes': 43,
                  'acute_liver_failure': 44, 'fluid_overload': 45, 'swelling_of_stomach': 46,
                  'swelled_lymph_nodes': 47, 'malaise': 48, 'blurred_and_distorted_vision': 49, 'phlegm': 50,
                  'throat_irritation': 51, 'redness_of_eyes': 52, 'sinus_pressure': 53, 'runny_nose': 54,
                  'congestion': 55, 'chest_pain': 56, 'weakness_in_limbs': 57, 'fast_heart_rate': 58,
                  'pain_during_bowel_movements': 59, 'pain_in_anal_region': 60, 'bloody_stool': 61,
                  'irritation_in_anus': 62, 'neck_pain': 63, 'dizziness': 64, 'cramps': 65, 'bruising': 66,
                  'obesity': 67, 'swollen_legs': 68, 'swollen_blood_vessels': 69, 'puffy_face_and_eyes': 70,
                  'enlarged_thyroid': 71, 'brittle_nails': 72, 'swollen_extremeties': 73, 'excessive_hunger': 74,
                  'extra_marital_contacts': 75, 'drying_and_tingling_lips': 76, 'slurred_speech': 77,
                  'knee_pain': 78, 'hip_joint_pain': 79, 'muscle_weakness': 80, 'stiff_neck': 81,
                  'swelling_joints': 82, 'movement_stiffness': 83, 'spinning_movements': 84, 'loss_of_balance': 85,
                  'unsteadiness': 86, 'weakness_of_one_body_side': 87, 'loss_of_smell': 88,
                  'bladder_discomfort': 89, 'foul_smell_of urine': 90, 'continuous_feel_of_urine': 91,
                  'passage_of_gases': 92, 'internal_itching': 93, 'toxic_look_(typhos)': 94, 'depression': 95,
                  'irritability': 96, 'muscle_pain': 97, 'altered_sensorium': 98, 'red_spots_over_body': 99,
                  'belly_pain': 100, 'abnormal_menstruation': 101, 'dischromic _patches': 102,
                  'watering_from_eyes': 103, 'increased_appetite': 104, 'polyuria': 105, 'family_history': 106,
                  'mucoid_sputum': 107, 'rusty_sputum': 108, 'lack_of_concentration': 109,
                  'visual_disturbances': 110, 'receiving_blood_transfusion': 111,
                  'receiving_unsterile_injections': 112, 'coma': 113, 'stomach_bleeding': 114,
                  'distention_of_abdomen': 115, 'history_of_alcohol_consumption': 116, 'fluid_overload.1': 117,
                  'blood_in_sputum': 118, 'prominent_veins_on_calf': 119, 'palpitations': 120,
                  'painful_walking': 121, 'pus_filled_pimples': 122, 'blackheads': 123, 'scurring': 124,
                  'skin_peeling': 125, 'silver_like_dusting': 126, 'small_dents_in_nails': 127,
                  'inflammatory_nails': 128, 'blister': 129, 'red_sore_around_nose': 130,
                  'yellow_crust_ooze': 131}

diseases_list = {15: 'Fungal infection', 4: 'Allergy', 16: 'GERD', 9: 'Chronic cholestasis', 14: 'Drug Reaction',
                  33: 'Peptic ulcer diseae', 1: 'AIDS', 12: 'Diabetes ', 17: 'Gastroenteritis',
                  6: 'Bronchial Asthma', 23: 'Hypertension ', 30: 'Migraine', 7: 'Cervical spondylosis',
                  32: 'Paralysis (brain hemorrhage)', 28: 'Jaundice', 29: 'Malaria', 8: 'Chicken pox',
                  11: 'Dengue', 37: 'Typhoid', 40: 'hepatitis A', 19: 'Hepatitis B', 20: 'Hepatitis C',
                  21: 'Hepatitis D', 22: 'Hepatitis E', 3: 'Alcoholic hepatitis', 36: 'Tuberculosis',
                  10: 'Common Cold', 34: 'Pneumonia', 13: 'Dimorphic hemmorhoids(piles)', 18: 'Heart attack',
                  39: 'Varicose veins', 26: 'Hypothyroidism', 24: 'Hyperthyroidism', 25: 'Hypoglycemia',
                  31: 'Osteoarthristis', 5: 'Arthritis', 0: '(vertigo) Paroymsal  Positional Vertigo',
                  2: 'Acne', 38: 'Urinary tract infection', 35: 'Psoriasis', 27: 'Impetigo'}

ALL_SYMPTOMS_SORTED = sorted(symptoms_dict.keys())


def helper(dis):
    desc = description_df[description_df['Disease'] == dis]['Description']
    desc = " ".join([w for w in desc])

    pre = precautions_df[precautions_df['Disease'] == dis][
        ['Precaution_1', 'Precaution_2', 'Precaution_3', 'Precaution_4']]
    pre = [col for col in pre.values]

    med = medications_df[medications_df['Disease'] == dis]['Medication']
    med = [m for m in med.values]

    die = diets_df[diets_df['Disease'] == dis]['Diet']
    die = [d for d in die.values]

    wrkout = workout_df[workout_df['disease'] == dis]['workout']

    return desc, pre, med, die, wrkout


def get_predicted_value(patient_symptoms):
    input_vector = np.zeros(len(symptoms_dict))
    for item in patient_symptoms:
        if item in symptoms_dict:
            input_vector[symptoms_dict[item]] = 1
    return diseases_list[svc.predict([input_vector])[0]]


def build_report(predicted_disease):
    """Build a full, JSON-friendly report for a disease already in the ML dataset."""
    dis_des, precautions, medications, rec_diet, workout = helper(predicted_disease)

    my_precautions = []
    if precautions and len(precautions[0]) > 0:
        for p in precautions[0]:
            if isinstance(p, str) and p.strip():
                my_precautions.append(p)

    def parse_list_field(values):
        out = []
        for v in values:
            v = str(v)
            # fields are stored like "['A', 'B', 'C']"
            items = re.findall(r"'([^']+)'", v)
            out.extend(items if items else [v])
        return out

    return {
        "disease": predicted_disease.strip(),
        "description": dis_des,
        "precautions": my_precautions,
        "medications": parse_list_field(medications),
        "diet": parse_list_field(rec_diet),
        "workout": list(workout) if workout is not None else [],
    }


# ------------------------------------------------------------------
# Routes — pages
# ------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html", symptoms=ALL_SYMPTOMS_SORTED)


@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if request.method == 'POST':
        symptoms = request.form.get('symptoms')
        if not symptoms or symptoms == "Symptoms":
            message = "Please select at least one valid symptom."
            return render_template('index.html', message=message, symptoms=ALL_SYMPTOMS_SORTED)

        user_symptoms = [s.strip() for s in symptoms.split(',')]
        user_symptoms = [s.strip("[]' ") for s in user_symptoms if s.strip("[]' ")]
        valid_symptoms = [s for s in user_symptoms if s in symptoms_dict]

        if not valid_symptoms:
            message = "None of the entered symptoms were recognized. Please pick from the suggested list."
            return render_template('index.html', message=message, symptoms=ALL_SYMPTOMS_SORTED)

        predicted_disease = get_predicted_value(valid_symptoms)
        report = build_report(predicted_disease)

        return render_template(
            'index.html',
            symptoms=ALL_SYMPTOMS_SORTED,
            predicted_disease=report["disease"],
            dis_des=report["description"],
            my_precautions=report["precautions"],
            medications=report["medications"],
            my_diet=report["diet"],
            workout=report["workout"],
        )

    return render_template('index.html', symptoms=ALL_SYMPTOMS_SORTED)


@app.route('/api/predict', methods=['POST'])
def api_predict():
    """JSON API used by the modern front-end (fetch-based) symptom checker."""
    data = request.get_json(silent=True) or {}
    user_symptoms = data.get("symptoms", [])
    user_symptoms = [s.strip() for s in user_symptoms if isinstance(s, str) and s.strip()]
    valid_symptoms = [s for s in user_symptoms if s in symptoms_dict]

    if not valid_symptoms:
        return jsonify({"error": "No valid symptoms recognized. Please pick from the suggested list."}), 400

    predicted_disease = get_predicted_value(valid_symptoms)
    report = build_report(predicted_disease)
    return jsonify(report)


@app.route('/about')
def about():
    return render_template("about.html")


@app.route('/contact')
def contact():
    return render_template("contact.html")


@app.route('/developer')
def developer():
    return render_template("developer.html")


@app.route('/blog')
def blog():
    return render_template("blog.html")


# ------------------------------------------------------------------
# AI Chatbot
# ------------------------------------------------------------------
GREETINGS = {"hi", "hello", "hey", "salam", "assalamualaikum", "asalam o alaikum", "hi there", "hello there"}

ALL_ML_DISEASES = sorted(set(d.strip() for d in diseases_list.values()))


def normalize(text):
    return re.sub(r"\s+", " ", text.lower()).strip()


def find_ml_disease_match(text):
    text_n = normalize(text)
    for d in ALL_ML_DISEASES:
        if normalize(d) in text_n:
            return d
    # fuzzy match on whole message against disease names
    match = difflib.get_close_matches(text_n, [normalize(d) for d in ALL_ML_DISEASES], n=1, cutoff=0.8)
    if match:
        for d in ALL_ML_DISEASES:
            if normalize(d) == match[0]:
                return d
    return None


def find_extra_disease_match(text):
    text_n = normalize(text)
    for key, info in EXTRA_DISEASES.items():
        if key in text_n or normalize(info["display"]) in text_n:
            return key
    match = difflib.get_close_matches(text_n, list(EXTRA_DISEASES.keys()), n=1, cutoff=0.75)
    if match:
        return match[0]
    return None


def extract_symptoms_from_text(text):
    text_n = normalize(text).replace("-", " ")
    found = []
    for symptom in symptoms_dict:
        pretty = symptom.replace("_", " ").strip()
        if pretty and pretty in text_n:
            found.append(symptom)
    return found


def call_llm_fallback(user_message, history):
    """
    Optional generative fallback for questions outside the local knowledge base
    (e.g. diseases not covered above). Only used if an API key is configured
    via environment variable. Safe to leave unset — the bot still works fully
    offline using the local medical knowledge base.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        system = (
            "You are a careful, friendly medical-information assistant embedded in a "
            "'MediCare AI' web app. Explain conditions, general precautions, common "
            "over-the-counter care, diet, and lifestyle tips in short, clear bullet points. "
            "Always remind the user this is not a diagnosis and to consult a licensed doctor "
            "for anything serious, urgent, or persistent."
        )
        msgs = history + [{"role": "user", "content": user_message}]
        resp = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=500,
            system=system,
            messages=msgs,
        )
        return "".join(b.text for b in resp.content if b.type == "text")
    except Exception:
        return None


@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    history = data.get("history") or []

    if not message:
        return jsonify({"reply": "Please type a message so I can help you.", "type": "text"})

    msg_n = normalize(message)

    # 1) Greeting
    if msg_n in GREETINGS:
        return jsonify({
            "reply": "Hello! 👋 I'm your MediCare AI assistant. Tell me your symptoms "
                      "(e.g. \"I have fever, headache and chills\") or ask me about any "
                      "disease, its precautions, medication or diet.",
            "type": "text",
        })

    # 2) Does the message look like a symptom list?
    found_symptoms = extract_symptoms_from_text(message)
    if len(found_symptoms) >= 2:
        predicted_disease = get_predicted_value(found_symptoms)
        report = build_report(predicted_disease)
        return jsonify({"reply": None, "type": "report", "report": report,
                         "matched_symptoms": [s.replace('_', ' ') for s in found_symptoms]})

    # 3) Direct disease lookup — ML-trained disease
    ml_match = find_ml_disease_match(message)
    if ml_match:
        report = build_report(ml_match)
        return jsonify({"reply": None, "type": "report", "report": report})

    # 4) Direct disease lookup — extended local knowledge base
    extra_match = find_extra_disease_match(message)
    if extra_match:
        info = EXTRA_DISEASES[extra_match]
        report = {
            "disease": info["display"],
            "description": info["description"],
            "precautions": info["precautions"],
            "medications": info["medications"],
            "diet": info["diet"],
            "workout": info["workout"],
        }
        return jsonify({"reply": None, "type": "report", "report": report})

    # 5) One symptom only — ask for more
    if len(found_symptoms) == 1:
        return jsonify({
            "reply": f"I noticed \"{found_symptoms[0].replace('_', ' ')}\". Could you list a "
                      f"couple more symptoms so I can narrow down a possible condition?",
            "type": "text",
        })

    # 6) Try optional generative fallback (only if API key configured)
    llm_reply = call_llm_fallback(message, history)
    if llm_reply:
        return jsonify({"reply": llm_reply, "type": "text"})

    # 7) Graceful default
    return jsonify({
        "reply": "I couldn't match that to a condition in my knowledge base yet. Try naming "
                  "a disease directly (e.g. \"tell me about migraine\") or describe symptoms "
                  "like \"cough, high fever, chest pain\". For anything urgent or serious, "
                  "please consult a licensed doctor.",
        "type": "text",
    })


@app.route('/api/symptoms', methods=['GET'])
def api_symptoms():
    """Used by the front-end symptom search box for autocomplete."""
    return jsonify({"symptoms": ALL_SYMPTOMS_SORTED})


if __name__ == '__main__':
    app.run(debug=True)
