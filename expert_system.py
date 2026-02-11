"""
Expert System Module for Financial Health Diagnosis
This module implements a rule-based expert system to classify 
financial health based on IF-THEN rules.
"""


class FinancialExpertSystem:
    """
    Rule-based Expert System for financial health diagnosis.
    
    Classifications:
    - SEHAT: Good financial health
    - WASPADA: Warning state, needs attention
    - RISIKO TINGGI: High risk, critical situation
    """
    
    def __init__(self):
        """Initialize the expert system with rule definitions."""
        self.rules = {
            'RISIKO TINGGI': [],
            'WASPADA': [],
            'SEHAT': []
        }
        self._define_rules()
    
    def _define_rules(self):
        """Define the IF-THEN rules for classification."""
        # High Risk Rules
        self.rules['RISIKO TINGGI'] = [
            {
                'condition': lambda m, e, s, d: e > m,
                'description': 'Pengeluaran melebihi pendapatan'
            },
            {
                'condition': lambda m, e, s, d: d > (m * 0.5),
                'description': 'Utang melebihi 50% dari pendapatan'
            },
            {
                'condition': lambda m, e, s, d: s < (m * 0.05),
                'description': 'Tabungan kurang dari 5% dari pendapatan'
            },
            {
                'condition': lambda m, e, s, d: (e / m) > 0.9 and d > (m * 0.3),
                'description': 'Pengeluaran >90% dan utang >30% dari pendapatan'
            }
        ]
        
        # Warning Rules
        self.rules['WASPADA'] = [
            {
                'condition': lambda m, e, s, d: (e / m) > 0.75 and (e / m) <= 0.9,
                'description': 'Pengeluaran 75-90% dari pendapatan'
            },
            {
                'condition': lambda m, e, s, d: (s / m) < 0.1 and (s / m) >= 0.05,
                'description': 'Tabungan 5-10% dari pendapatan (terlalu rendah)'
            },
            {
                'condition': lambda m, e, s, d: d > (m * 0.3) and d <= (m * 0.5),
                'description': 'Utang 30-50% dari pendapatan'
            },
            {
                'condition': lambda m, e, s, d: e > (m * 0.7) and (m - e) < (d / 12),
                'description': 'Sisa pendapatan tidak cukup untuk cicilan bulanan'
            }
        ]
        
        # Healthy Rules
        self.rules['SEHAT'] = [
            {
                'condition': lambda m, e, s, d: (e / m) <= 0.75 and (s / m) >= 0.1 and d <= (m * 0.3),
                'description': 'Pengeluaran <75%, Tabungan >10%, Utang <30%'
            },
            {
                'condition': lambda m, e, s, d: e < m and (s / m) >= 0.15 and d <= (m * 0.2),
                'description': 'Keuangan sehat dengan tabungan kuat'
            }
        ]
    
    def diagnose(self, monthly_income, monthly_expense, savings, debt):
        """
        Diagnose financial health based on input parameters.
        
        Args:
            monthly_income (float): Monthly income in Rupiah
            monthly_expense (float): Monthly expense in Rupiah
            savings (float): Total savings in Rupiah
            debt (float): Total debt in Rupiah
        
        Returns:
            tuple: (status, explanation, rules_triggered)
                - status: 'SEHAT', 'WASPADA', or 'RISIKO TINGGI'
                - explanation: Detailed explanation of diagnosis
                - rules_triggered: List of triggered rules
        """
        rules_triggered = []
        status = 'SEHAT'  # Default status
        
        # Check High Risk Rules
        for rule in self.rules['RISIKO TINGGI']:
            if rule['condition'](monthly_income, monthly_expense, savings, debt):
                rules_triggered.append(rule['description'])
                status = 'RISIKO TINGGI'
        
        # If not high risk, check warning rules
        if status != 'RISIKO TINGGI':
            for rule in self.rules['WASPADA']:
                if rule['condition'](monthly_income, monthly_expense, savings, debt):
                    rules_triggered.append(rule['description'])
                    status = 'WASPADA'
        
        # Generate explanation
        explanation = self._generate_explanation(
            status, monthly_income, monthly_expense, savings, debt, rules_triggered
        )
        
        return status, explanation, rules_triggered
    
    def _generate_explanation(self, status, income, expense, savings, debt, rules):
        """
        Generate detailed explanation of diagnosis.
        
        Args:
            status (str): Financial status
            income (float): Monthly income
            expense (float): Monthly expense
            savings (float): Total savings
            debt (float): Total debt
            rules (list): Triggered rules
        
        Returns:
            str: Detailed explanation
        """
        expense_ratio = (expense / income) * 100
        savings_ratio = (savings / income) * 100
        debt_ratio = (debt / income) * 100
        monthly_surplus = income - expense
        
        explanation = f"""
 **DIAGNOSIS KESEHATAN KEUANGAN**

Status: **{status}**

 **Metrik Keuangan:**
- Pengeluaran: Rp {expense:,.0f} ({expense_ratio:.1f}% dari pendapatan)
- Tabungan: Rp {savings:,.0f} ({savings_ratio:.1f}% dari pendapatan)
- Utang: Rp {debt:,.0f} ({debt_ratio:.1f}% dari pendapatan)
- Surplus Bulanan: Rp {monthly_surplus:,.0f}

 **Aturan yang Terpicu:**
"""
        
        if rules:
            for i, rule in enumerate(rules, 1):
                explanation += f"{i}. {rule}\n"
        else:
            explanation += "Tidak ada aturan risiko yang terpicu - Keuangan dalam kondisi baik!\n"
        
        # Add recommendations
        explanation += self._get_recommendations(status, income, expense, savings, debt)
        
        return explanation
    
    def _get_recommendations(self, status, income, expense, savings, debt):
        """
        Provide financial recommendations based on status.
        
        Args:
            status (str): Financial status
            income (float): Monthly income
            expense (float): Monthly expense
            savings (float): Total savings
            debt (float): Total debt
        
        Returns:
            str: Recommendations
        """
        recommendations = "\n **Rekomendasi:**\n"
        
        if status == 'RISIKO TINGGI':
            recommendations += """
1.  PRIORITAS TINGGI: Kurangi pengeluaran segera
2.  Ciptakan budget ketat dan ikuti dengan disiplin
3.  Fokus pada pembayaran utang, terutama yang berbunga tinggi
4.  Pertimbangkan konsultasi dengan advisor keuangan profesional
5.  Hindari pengeluaran tambahan yang tidak perlu
"""
        elif status == 'WASPADA':
            recommendations += """
1.  Pantau pengeluaran dengan lebih ketat
2.  Target: kurangi pengeluaran menjadi <75% dari pendapatan
3.  Tingkatkan tabungan menjadi minimal 10% dari pendapatan
4.  Buat rencana pembayaran utang yang terukur
5.  Review keuangan bulanan untuk tracking progress
"""
        else:  # SEHAT
            recommendations += """
1.  Pertahankan disiplin finansial saat ini
2.  Terus tingkatkan tabungan untuk emergency fund
3.  Pertimbangkan investasi jangka panjang
4.  Jaga agar utang tetap rendah
5.  Rencanakan tujuan finansial jangka panjang (pensiun, aset)
"""
        
        return recommendations


def diagnose_financial_health(monthly_income, monthly_expense, savings, debt):
    """
    Convenience function to perform financial diagnosis.
    
    Args:
        monthly_income (float): Monthly income
        monthly_expense (float): Monthly expense
        savings (float): Total savings
        debt (float): Total debt
    
    Returns:
        dict: Diagnosis results including status and explanation
    """
    expert_system = FinancialExpertSystem()
    status, explanation, rules = expert_system.diagnose(
        monthly_income, monthly_expense, savings, debt
    )
    
    return {
        'status': status,
        'explanation': explanation,
        'rules_triggered': rules
    }

