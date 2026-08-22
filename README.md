#  Diabetic Navigator Platform

An intelligent, AI-powered **Diabetes Screening, Risk Prediction & Personalized Nutrition Care Platform** built with **Python**, **Streamlit**, **Scikit-Learn Machine Learning**, and **Google Gemini AI**.


## 📁 Project Architecture

```
Diabetic_Navigator/
├── app.py                      # Main Streamlit web application & wizard flow
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Containerized deployment configuration
├── .streamlit/
│   └── config.toml             # Production theme and server settings
├── modules/
│   ├── __init__.py
│   ├── clinical_engine.py      # ADA medical guidelines risk engine & score calculator
│   ├── ml_model.py             # Trained ML classifier model for risk prediction
│   ├── ai_navigator.py         # Google Gemini LLM integration & offline fallback engine
│   ├── pdf_generator.py        # ReportLab PDF summary generator
│   └── ui_components.py        # Modern styling, gauges & progress components
└── README.md                   # Documentation
```
