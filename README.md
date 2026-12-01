# ICU Vision

A respiratory care triage project. It classifies a patient as **Normal / Warning / Emergency**
using 5 vital signs: SpO2, respiratory rate, heart rate, systolic BP and temperature.

There are two versions:
- a web app (Streamlit) with login and a shared log
- a desktop app (tkinter) with a medical theme

## Files
- `app.py` - the web app
- `icu_vision_gui.py` - the desktop app
- `recommendations.py` - the advice shown for each result
- `knn_model.pkl` / `scaler.pkl` - the trained KNN model and its scaler
- `requirements.txt` - the libraries
- `.streamlit/config.toml` - the colors of the web app

## Run the web app
    pip install -r requirements.txt
    streamlit run app.py

## Run the desktop app
    pip install -r requirements.txt
    python icu_vision_gui.py

The web app makes `app.db` and the desktop app makes `records.csv` the first time you use them.

Educational project with synthetic data. Not for real clinical use.
