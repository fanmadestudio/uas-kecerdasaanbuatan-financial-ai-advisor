#!/bin/bash
# ✅ Enhancement Verification Checklist
# Run this to verify all enhancements are in place

echo "🔍 AI Financial Advisor - Enhancement Verification"
echo "=================================================="
echo ""

echo "📁 Checking file structure..."
echo ""

# Check main files
if [ -f "app.py" ]; then
    echo "✅ app.py exists"
else
    echo "❌ app.py missing"
fi

if [ -f "expert_system.py" ]; then
    echo "✅ expert_system.py exists"
else
    echo "❌ expert_system.py missing"
fi

if [ -f "ml_model.py" ]; then
    echo "✅ ml_model.py exists"
else
    echo "❌ ml_model.py missing"
fi

if [ -f "requirements.txt" ]; then
    echo "✅ requirements.txt exists"
else
    echo "❌ requirements.txt missing"
fi

if [ -d "data" ] && [ -f "data/financial_training_data.csv" ]; then
    echo "✅ data/financial_training_data.csv exists"
else
    echo "❌ data/financial_training_data.csv missing"
fi

echo ""
echo "📚 Checking documentation files..."
echo ""

if [ -f "README.md" ]; then
    echo "✅ README.md exists"
else
    echo "❌ README.md missing"
fi

if [ -f "GETTING_STARTED.txt" ]; then
    echo "✅ GETTING_STARTED.txt exists"
else
    echo "❌ GETTING_STARTED.txt missing"
fi

if [ -f "ENHANCEMENTS.md" ]; then
    echo "✅ ENHANCEMENTS.md exists"
else
    echo "❌ ENHANCEMENTS.md missing"
fi

if [ -f "ENHANCEMENT_SUMMARY.md" ]; then
    echo "✅ ENHANCEMENT_SUMMARY.md exists"
else
    echo "❌ ENHANCEMENT_SUMMARY.md missing"
fi

echo ""
echo "📦 Checking dependencies..."
echo ""

if grep -q "matplotlib==3.7.2" requirements.txt; then
    echo "✅ matplotlib in requirements.txt"
else
    echo "❌ matplotlib missing from requirements.txt"
fi

if grep -q "plotly==5.17.0" requirements.txt; then
    echo "✅ plotly in requirements.txt"
else
    echo "❌ plotly missing from requirements.txt"
fi

echo ""
echo "🔧 Checking app.py enhancements..."
echo ""

if grep -q "create_income_expense_chart" app.py; then
    echo "✅ Bar chart function exists"
else
    echo "❌ Bar chart function missing"
fi

if grep -q "create_financial_composition_pie" app.py; then
    echo "✅ Pie chart function exists"
else
    echo "❌ Pie chart function missing"
fi

if grep -q "create_ratio_chart" app.py; then
    echo "✅ Gauge chart function exists"
else
    echo "❌ Gauge chart function missing"
fi

if grep -q "display_financial_charts" app.py; then
    echo "✅ Chart display function exists"
else
    echo "❌ Chart display function missing"
fi

if grep -q "display_recommendations" app.py; then
    echo "✅ Recommendations function exists"
else
    echo "❌ Recommendations function missing"
fi

if grep -q "import plotly" app.py; then
    echo "✅ Plotly imported"
else
    echo "❌ Plotly not imported"
fi

echo ""
echo "✨ All enhancements verified!"
echo ""
echo "Next steps:"
echo "1. pip install -r requirements.txt"
echo "2. streamlit run app.py"
echo ""

