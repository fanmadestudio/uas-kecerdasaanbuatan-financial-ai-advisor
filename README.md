# 💰 AI Financial Decision Support System

## 📋 Project Overview

This is a complete Python web application built with **Streamlit** that combines:

1. **Rule-Based Expert System** - IF-THEN rules for financial health diagnosis
2. **Machine Learning Model** - Random Forest classifier for financial prediction
3. **Interactive Dashboard** - Clean, user-friendly Streamlit interface

---

## 📦 Project Structure

```
financial-ai-advisor/
├── app.py                    # Main Streamlit application
├── expert_system.py          # Rule-based expert system
├── ml_model.py               # Machine learning model (Random Forest)
├── requirements.txt          # Python dependencies
├── data/
│   └── financial_training_data.csv     # Training dataset
└── README.md                 # This file
```

---

## 🚀 Installation & Setup

### 1. Install Dependencies

```bash
cd financial-ai-advisor
pip install -r requirements.txt
```

### 2. Run the Application

```bash
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`

---

## 🎯 Features

### A. User Input Form

- Monthly Income (Pendapatan Bulanan)
- Monthly Expense (Pengeluaran Bulanan)
- Total Savings (Total Tabungan)
- Total Debt (Total Utang)

### B. Expert System Diagnosis

Classifies financial health into:

- **🟢 SEHAT** (Healthy) - Good financial condition
- **🟡 WASPADA** (Warning) - Needs attention
- **🔴 RISIKO TINGGI** (High Risk) - Critical situation

**Rules Evaluated:**

- Expense > Income
- Savings < 10% of Income
- Debt > 50% of Income
- Expense-to-Income Ratios
- Debt-to-Income Ratios

### C. Machine Learning Prediction

Random Forest model predicts:

- **Aman** (Safe/Secure)
- **Tidak Aman** (Not Safe/Risky)

With confidence scores for each class.

### D. Financial Metrics Analysis

- Expense Ratio
- Savings Ratio
- Debt Ratio
- Monthly Surplus
- Detailed financial breakdown

### E. Personalized Recommendations

- For SEHAT status: Maintain discipline, increase investments
- For WASPADA status: Reduce expenses, increase savings target
- For RISIKO TINGGI: Emergency cost-cutting, debt prioritization

---

## 📊 Dataset Format

The `financial_training_data.csv` contains:

- **income**: Monthly income (Rp)
- **expense**: Monthly expense (Rp)
- **savings**: Total savings (Rp)
- **debt**: Total debt (Rp)
- **financial_status**: Target status (Aman / Tidak Aman)

Sample data includes 30 realistic financial scenarios.

---

## 🤖 Machine Learning Model

### Algorithm: Random Forest Classifier

- **Estimators**: 100 trees
- **Max Depth**: 10
- **Train/Test Split**: 80/20
- **Features**: income, expense, savings, debt
- **Target**: financial_status

### Model Performance

The model is automatically trained on first run and saved as:

- `financial_model.pkl` (trained model)
- `label_encoder.pkl` (target encoder)

---

## 💡 Expert System Rules

### High Risk (RISIKO TINGGI) Rules:

1. Expense > Income
2. Debt > 50% of Income
3. Savings < 5% of Income
4. Expense > 90% AND Debt > 30%

### Warning (WASPADA) Rules:

1. Expense 75%-90% of Income
2. Savings 5%-10% of Income
3. Debt 30%-50% of Income
4. Monthly surplus insufficient for debt payments

### Healthy (SEHAT) Rules:

1. Expense < 75%, Savings > 10%, Debt < 30%
2. Expense < Income, Strong savings, Low debt

---

## 🎨 UI Features

- Clean, responsive Streamlit interface
- Color-coded status indicators (🔴🟡🟢)
- Currency formatting (Indonesian Rupiah)
- Tabbed results view
- Sidebar with information
- Real-time metrics calculation
- Progress indicators for confidence scores

---

## 🔧 Technical Stack

- **Framework**: Streamlit 1.28.1
- **ML Library**: Scikit-learn 1.3.1
- **Data Processing**: Pandas 2.0.3
- **Numerical**: NumPy 1.24.3
- **Language**: Python 3.8+

---

## 📝 Usage Example

1. **Start the app**: `streamlit run app.py`
2. **Enter financial data**:
   - Income: Rp 5,000,000
   - Expense: Rp 2,000,000
   - Savings: Rp 1,500,000
   - Debt: Rp 500,000
3. **Click "Analisa Keuangan" button**
4. **View results**:
   - Expert System diagnosis with rules triggered
   - ML prediction with confidence scores
   - Financial metrics summary
   - Personalized recommendations

---

## 🎓 Academic Project

This system is designed for:

- University coursework on AI & Machine Learning
- Financial Decision Support Systems
- Expert Systems & Rule-Based AI
- Practical ML applications

---

## 📄 File Descriptions

### `app.py`

- Main Streamlit application
- User interface & interaction
- Results display and formatting
- Model initialization

### `expert_system.py`

- FinancialExpertSystem class
- Rule definitions and conditions
- Financial health diagnosis
- Recommendation generation

### `ml_model.py`

- FinancialMLModel class
- Random Forest training
- Model prediction
- Feature importance analysis
- Model persistence (save/load)

### `requirements.txt`

- All required Python packages with versions

### `financial_training_data.csv`

- Training dataset
- 30 financial scenarios
- Realistic values in Indonesian Rupiah

---

## ⚙️ Configuration

No external API keys or authentication required. The system is fully self-contained:

- Models are retrained automatically on first run
- Trained models are cached for subsequent runs
- No internet connection required after installation
- Data is processed locally

---

## 🐛 Troubleshooting

### Issue: Module not found errors

**Solution**: Ensure all requirements are installed:

```bash
pip install -r requirements.txt
```

### Issue: "Model files not found"

**Solution**: Delete `financial_model.pkl` and `label_encoder.pkl`, then restart the app to retrain.

### Issue: CSV file not found

**Solution**: Ensure `data/financial_training_data.csv` exists in the correct location.

---

## 📚 Learning Resources

The code includes detailed comments and docstrings for:

- Expert system implementation
- ML model training pipeline
- Streamlit best practices
- Python code organization

---

## 🎯 Future Enhancements

Possible improvements:

- More sophisticated ML models (Gradient Boosting, Neural Networks)
- Additional expert system rules
- Data visualization (charts, graphs)
- User data persistence/database
- Multi-user support
- Financial goal tracking
- Investment recommendations
- Historical data analysis

---

## 📧 Support

For questions or issues with the implementation, refer to the code comments and docstrings which provide detailed explanations.

---

## ✅ Checklist

- ✅ Rule-based Expert System (IF-THEN rules)
- ✅ Machine Learning Model (Random Forest)
- ✅ Streamlit Dashboard with form
- ✅ Financial metrics analysis
- ✅ Personalized recommendations
- ✅ Clean, readable code
- ✅ Complete documentation
- ✅ Training dataset with realistic data
- ✅ No placeholders - fully working code
- ✅ Suitable for academic/university projects

---

**Created**: February 2026  
**Status**: Production Ready ✅

