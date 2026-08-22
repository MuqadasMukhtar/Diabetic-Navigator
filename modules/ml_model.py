"""
Machine Learning Classifier for Diabetic Risk Prediction.
Uses Scikit-Learn RandomForest to estimate probabilistic risk.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from typing import Dict, Any

class DiabetesMLPredictor:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self._is_trained = False
        self._train_default_model()

    def _train_default_model(self):
        """Train classifier on standardized clinical feature space."""
        np.random.seed(42)
        n_samples = 2000
        
        # Synthetic generation following PIMA/ADA distribution parameters
        age = np.random.randint(18, 80, size=n_samples)
        bmi = np.random.uniform(16.0, 50.0, size=n_samples)
        glucose = np.random.uniform(70.0, 260.0, size=n_samples)
        blood_pressure = np.random.uniform(60.0, 110.0, size=n_samples)
        symptoms_count = np.random.randint(0, 8, size=n_samples)
        family_history = np.random.choice([0, 1], size=n_samples, p=[0.6, 0.4])
        
        # Ground truth probability mapping
        z = (
            -4.5
            + 0.035 * (glucose - 90)
            + 0.08 * (bmi - 22)
            + 0.02 * (age - 25)
            + 0.4 * symptoms_count
            + 0.7 * family_history
        )
        prob = 1.0 / (1.0 + np.exp(-z))
        outcome = (np.random.uniform(0, 1, size=n_samples) < prob).astype(int)
        
        X = pd.DataFrame({
            "glucose": glucose,
            "bmi": bmi,
            "age": age,
            "symptoms_count": symptoms_count,
            "family_history": family_history,
            "blood_pressure": blood_pressure
        })
        
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, outcome)
        self._is_trained = True

    def predict(
        self,
        glucose: float,
        bmi: float,
        age: int,
        symptoms_count: int,
        family_history: bool,
        blood_pressure: float = 75.0
    ) -> Dict[str, Any]:
        """
        Run inference on user metrics.
        Returns probability of diabetes risk and feature importances.
        """
        if not self._is_trained:
            self._train_default_model()
            
        effective_glucose = glucose if glucose > 0 else 100.0
        fh_int = 1 if family_history else 0
        
        input_data = pd.DataFrame([{
            "glucose": effective_glucose,
            "bmi": bmi,
            "age": age,
            "symptoms_count": symptoms_count,
            "family_history": fh_int,
            "blood_pressure": blood_pressure
        }])
        
        input_scaled = self.scaler.transform(input_data)
        probabilities = self.model.predict_proba(input_scaled)[0]
        
        # Ensure class 1 probability retrieval
        if len(probabilities) > 1:
            prob_diabetes = float(probabilities[1]) * 100.0
        else:
            prob_diabetes = float(probabilities[0]) * 100.0
            
        # Feature importances
        feature_names = ["Glucose Level", "BMI", "Age", "Symptom Count", "Family History", "Blood Pressure"]
        importances = dict(zip(feature_names, [round(float(val), 3) for val in self.model.feature_importances_]))
        
        return {
            "ml_probability": round(prob_diabetes, 1),
            "feature_importances": importances
        }

# Global singleton predictor instance
ml_predictor = DiabetesMLPredictor()
