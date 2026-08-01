# MediCare AI — Personalized Medical Recommendation System

An upgraded version of the original *Medicine Recommendation System*: same
trained ML model, brand-new "clinical chart" front end, and a built-in AI
health chatbot.

## What's new vs. the original repo
- **Fully redesigned front end** — custom "clinical chart" theme (Fraunces +
  IBM Plex Sans/Mono), animated ECG vitals card, a searchable symptom
  "prescription pad" with chips instead of a plain text box, tabbed report
  cards (Precautions / Medications / Diet / Workout).
- **AI chatbot widget** (floating button, bottom-right) that:
  - Understands plain sentences like *"I have fever, headache and chills"*
    and runs them through the same ML model.
  - Answers direct questions about any of the **41 diseases** the model was
    trained on (`datasets/*.csv`).
  - Also knows **20+ extra common conditions** (COVID-19, anemia, insomnia,
    kidney stones, gastritis, etc.) via `datasets/extra_diseases.json`, so it
    can talk about more than just the ML model's training set.
  - Optionally calls a real LLM (Claude, via the `anthropic` Python SDK) for
    anything outside its local knowledge base — **only if you set an
    `ANTHROPIC_API_KEY` environment variable**. Without a key, the bot still
    works fully offline using the rule-based knowledge base above.
- New JSON API (`/api/predict`, `/api/chat`, `/api/symptoms`) used by the
  new front end, alongside the original form-based `/predict` route (kept
  for compatibility).

## Honesty note about "all diseases"
The prediction *model* itself was trained on a public Kaggle dataset with
**41 diseases and 132 symptoms** — retraining it on every known disease
would need a much larger labeled dataset, which wasn't part of this repo.
What this build adds instead is a second, independent layer: a chatbot
knowledge base that already covers 20+ more common conditions, plus an
optional connection to a general-purpose LLM so it can meaningfully discuss
conditions outside that list too. This keeps predictions grounded in a real
trained model while making the chat experience much broader.

## Project structure
```
app.py                     Flask app (routes + prediction + chatbot logic)
datasets/                  CSV knowledge base + extra_diseases.json
models/svc.pkl             Pre-trained scikit-learn SVC classifier
templates/                 Jinja2 HTML (base, index, about, blog, contact, developer)
static/css/style.css       Design system
static/js/main.js          Symptom checker + chatbot front-end logic
static/img/img.png         Logo/image asset
requirements.txt
```

## Setup
```bash
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
python app.py
```
Then open **http://127.0.0.1:5000**.

### Optional: enable the generative AI fallback
```bash
export ANTHROPIC_API_KEY="your-key-here"   # Windows: set ANTHROPIC_API_KEY=your-key-here
python app.py
```
Without this variable set, the chatbot still works — it just won't answer
questions completely outside its local knowledge base.

## Notes
- `scikit-learn` will print a version-mismatch warning when loading
  `svc.pkl` if your installed version differs from the one it was trained
  with — this is harmless but you can retrain the model with your own
  `scikit-learn` version using the included notebook if you want to remove it.
- This project is for educational purposes and is **not a medical diagnosis
  tool**. Always consult a licensed doctor for real medical concerns.
