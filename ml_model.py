"""
Machine Learning Module for Financial Prediction
This module implements a Random Forest classifier to predict 
financial status based on financial indicators.
"""

import os
import pickle
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    classification_report,
    accuracy_score,
    confusion_matrix,
    roc_curve,
    roc_auc_score
)


class FinancialMLModel:
    """
    Machine Learning model for financial status prediction.
    Uses RandomForestClassifier trained on financial data.
    """
    
    def __init__(self, model_path='financial_model.pkl', scaler_path='label_encoder.pkl'):
        """
        Initialize ML model.
        
        Args:
            model_path (str): Path to save/load the trained model
            scaler_path (str): Path to save/load the label encoder
        """
        self.model_path = model_path
        self.scaler_path = scaler_path
        self.model = None
        self.label_encoder = None
        self.feature_names = ['income', 'expense', 'savings', 'debt']
        self.target_name = 'financial_status'

    def _build_model(self):
        """Create a new RandomForest model instance with fixed config."""
        return RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )

    def _compute_roc_ovr(self, y_true, y_proba):
        """
        Compute One-vs-Rest ROC curves and AUC values for each class.

        Returns:
            tuple: (roc_curves, auc_per_class, auc_macro)
        """
        roc_curves = {}
        auc_per_class = {}

        for class_idx, class_name in enumerate(self.label_encoder.classes_):
            y_true_binary = (y_true == class_idx).astype(int)
            y_score = y_proba[:, class_idx]
            fpr, tpr, _ = roc_curve(y_true_binary, y_score)
            auc_value = roc_auc_score(y_true_binary, y_score)

            roc_curves[class_name] = {
                'fpr': fpr.tolist(),
                'tpr': tpr.tolist(),
                'auc': float(auc_value)
            }
            auc_per_class[class_name] = float(auc_value)

        auc_macro = float(np.mean(list(auc_per_class.values())))
        return roc_curves, auc_per_class, auc_macro
    
    def train(self, data_path):
        """
        Train the Random Forest model on financial data.
        
        Args:
            data_path (str): Path to the CSV file containing training data
        
        Returns:
            dict: Training results including accuracy and classification report
        """
        # Load data
        df = pd.read_csv(data_path)
        
        # Prepare features and target
        X = df[self.feature_names].copy()
        y = df[self.target_name].copy()
        
        # Encode target variable
        self.label_encoder = LabelEncoder()
        y_encoded = self.label_encoder.fit_transform(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
        )
        
        # Train Random Forest
        self.model = self._build_model()
        self.model.fit(X_train, y_train)

        # Evaluate model (training and testing)
        y_train_pred = self.model.predict(X_train)
        y_pred = self.model.predict(X_test)
        y_proba = self.model.predict_proba(X_test)
        accuracy_train = accuracy_score(y_train, y_train_pred)
        accuracy_test = accuracy_score(y_test, y_pred)

        # Generate report (both dict and text)
        report_dict = classification_report(
            y_test, y_pred,
            target_names=self.label_encoder.classes_,
            output_dict=True
        )

        report_text = classification_report(
            y_test, y_pred,
            target_names=self.label_encoder.classes_,
            output_dict=False
        )

        precision_macro = report_dict['macro avg']['precision']
        recall_macro = report_dict['macro avg']['recall']
        f1_macro = report_dict['macro avg']['f1-score']

        # Confusion matrix
        conf_mat = confusion_matrix(y_test, y_pred, labels=np.arange(len(self.label_encoder.classes_)))

        # ROC / AUC (One-vs-Rest)
        roc_curves, roc_auc_per_class, roc_auc_macro = self._compute_roc_ovr(y_test, y_proba)

        # Cross-validation (accuracy)
        cv_model = self._build_model()
        cv_scores = cross_val_score(cv_model, X, y_encoded, cv=5, scoring='accuracy', n_jobs=-1)
        cv_mean_accuracy = float(np.mean(cv_scores))
        cv_std_accuracy = float(np.std(cv_scores))

        # Overfitting detection
        overfitting_gap = float(abs(accuracy_train - accuracy_test))
        overfitting_warning = overfitting_gap > 0.10

        results = {
            'accuracy': accuracy_test,
            'accuracy_train': float(accuracy_train),
            'accuracy_test': float(accuracy_test),
            'precision_macro': float(precision_macro),
            'recall_macro': float(recall_macro),
            'f1_macro': float(f1_macro),
            'classification_report_dict': report_dict,
            'report_text': report_text,
            'confusion_matrix': conf_mat.tolist(),
            'class_names': self.label_encoder.classes_.tolist(),
            'roc_curves': roc_curves,
            'roc_auc_per_class': roc_auc_per_class,
            'roc_auc_macro': roc_auc_macro,
            'cv_scores': cv_scores.tolist(),
            'cv_mean_accuracy': cv_mean_accuracy,
            'cv_std_accuracy': cv_std_accuracy,
            'overfitting_gap': overfitting_gap,
            'overfitting_warning': overfitting_warning,
            'overfitting_message': "Model berpotensi overfitting" if overfitting_warning else "Model stabil",
            'n_features': len(self.feature_names),
            'n_samples': len(df),
            'test_size': len(X_test)
        }
        
        # Save model
        self.save_model()
        
        return results
    
    def predict(self, income, expense, savings, debt):
        """
        Predict financial status for new data.
        
        Args:
            income (float): Monthly income
            expense (float): Monthly expense
            savings (float): Total savings
            debt (float): Total debt
        
        Returns:
            dict: Prediction results including status and confidence
        """
        # Load model if not already loaded
        if self.model is None:
            self.load_model()
        
        # Prepare input
        X = np.array([[income, expense, savings, debt]])
        
        # Make prediction
        prediction_encoded = self.model.predict(X)[0]
        prediction_proba = self.model.predict_proba(X)[0]
        
        # Decode prediction
        prediction = self.label_encoder.inverse_transform([prediction_encoded])[0]
        
        # Get confidence scores
        confidence_dict = {
            self.label_encoder.classes_[i]: proba 
            for i, proba in enumerate(prediction_proba)
        }
        
        max_confidence = max(prediction_proba)
        
        return {
            'prediction': prediction,
            'confidence': max_confidence,
            'confidence_scores': confidence_dict,
            'input_features': {
                'income': income,
                'expense': expense,
                'savings': savings,
                'debt': debt
            }
        }
    
    def save_model(self):
        """Save trained model and label encoder to disk."""
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
        
        with open(self.scaler_path, 'wb') as f:
            pickle.dump(self.label_encoder, f)
    
    def load_model(self):
        """Load trained model and label encoder from disk."""
        if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
            with open(self.model_path, 'rb') as f:
                self.model = pickle.load(f)
            
            with open(self.scaler_path, 'rb') as f:
                self.label_encoder = pickle.load(f)
        else:
            raise FileNotFoundError(
                f"Model files not found. Please train the model first. "
                f"Expected: {self.model_path}, {self.scaler_path}"
            )
    
    def get_feature_importance(self):
        """
        Get feature importance from trained model.
        
        Returns:
            dict: Feature names and their importance scores
        """
        if self.model is None:
            self.load_model()
        
        importance = self.model.feature_importances_
        
        return {
            feature: importance_score
            for feature, importance_score in zip(self.feature_names, importance)
        }


def train_financial_model(data_path='data/financial_training_data.csv'):
    """
    Convenience function to train the financial ML model.
    
    Args:
        data_path (str): Path to training data CSV file
    
    Returns:
        dict: Training results
    """
    model = FinancialMLModel()
    results = model.train(data_path)
    return results


def predict_financial_status(income, expense, savings, debt):
    """
    Convenience function to predict financial status using trained model.
    
    Args:
        income (float): Monthly income
        expense (float): Monthly expense
        savings (float): Total savings
        debt (float): Total debt
    
    Returns:
        dict: Prediction results
    """
    model = FinancialMLModel()
    prediction = model.predict(income, expense, savings, debt)
    return prediction


def get_hybrid_decision(expert_status, ml_status, ml_confidence):
    """
    Formal agreement-confidence hybrid decision model.

    Returns:
        dict: final decision, confidence level, and reason
    """
    if expert_status == ml_status:
        return {
            'final_status': ml_status,
            'confidence_level': "HIGH",
            'reason': "Sistem Pakar dan ML memberikan status yang sama."
        }

    if ml_confidence > 0.80:
        return {
            'final_status': ml_status,
            'confidence_level': "ML DOMINANT",
            'reason': "Terjadi konflik, namun confidence ML > 80% sehingga keputusan mengikuti ML."
        }

    if ml_confidence < 0.60:
        return {
            'final_status': expert_status,
            'confidence_level': "EXPERT DOMINANT",
            'reason': "Terjadi konflik dan confidence ML < 60%, sehingga keputusan mengikuti Sistem Pakar."
        }

    return {
        'final_status': "REVIEW NEEDED",
        'confidence_level': "MEDIUM",
        'reason': "Konflik antara Sistem Pakar dan ML dengan confidence ML pada area abu-abu (60%-80%)."
    }


if __name__ == '__main__':
    # For testing purposes
    results = train_financial_model()
    print("Model Training Results:")
    print(f"Train Accuracy: {results['accuracy_train']:.2%}")
    print(f"Test Accuracy: {results['accuracy_test']:.2%}")
    print(f"Macro F1: {results['f1_macro']:.4f}")
