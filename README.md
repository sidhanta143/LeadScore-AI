# LeadScore AI — Random Forest Web App

A local web application that connects the supplied `lead_scoring_model.pkl` RandomForestClassifier to a responsive lead-conversion dashboard.

## Run on Windows

1. Install Python 3.10–3.12.
2. Open Command Prompt in this folder.
3. Create and activate a virtual environment:

   ```bash
   py -3.11 -m venv .venv
   .venv\Scripts\activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the application:

   ```bash
   uvicorn main:app --reload
   ```

6. Open http://127.0.0.1:8000 in your browser. API documentation: http://127.0.0.1:8000/docs

## Model inputs and important preprocessing note

The backend reads the exact 34 feature names stored in the uploaded model's `feature_names_in_` attribute and sends them in that order. The interface includes all 34 fields. It uses numeric inputs for the five numeric/binary fields and the five label-encoded categorical fields, plus checkboxes for the 24 one-hot columns.

**The uploaded model file does not contain the original LabelEncoder/OneHotEncoder objects or their category-to-integer mappings.** Therefore, the categorical code fields (`Last Activity`, `Country`, `Specialization`, `What is your current occupation`, `Last Notable Activity`) must be filled with the same integer codes produced during training. Do not guess these mappings. The one-hot fields should be selected consistently with the original training preprocessing (normally one selected origin and one selected source, where applicable).

For fully user-friendly dropdowns, add the original encoder files or share the training notebook so the exact mappings and any preprocessing can be recovered. This app does not invent those mappings.

## Model compatibility

The supplied pickle was saved with scikit-learn 1.6.1. The requirements pin that version because loading scikit-learn pickle files across versions can cause compatibility warnings or incorrect behaviour. Use the same Python/scikit-learn environment as training where possible. Only load pickle files that you trust.

## API

- `GET /api/health` — checks that the model is loaded.
- `POST /api/predict` — accepts `{ "features": { ...34 exact feature names... } }` and returns class prediction and model probability.
