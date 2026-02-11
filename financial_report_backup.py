"""
Personal Financial Report Module
Modul untuk laporan keuangan personal yang professional dan comprehensive.

Fitur:
- Perhitungan aset dan liabilitas otomatis
- Visualisasi distribusi aset & liabilitas
- Analisa finansial berbasis rule
- KPI cards dan metrics
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime


# ============================================================================
# 1. STRUKTUR DATA & HELPER FUNCTIONS
# ============================================================================

def initialize_financial_data():
    """
    Inisialisasi struktur data aset dan liabilitas.
    Gunakan session state untuk menyimpan data.
    """
    if 'financial_report' not in st.session_state:
        st.session_state.financial_report = {
            'assets': {
                'cash_savings': 0,
                'deposits': 0,
                'stocks': 0,
                'crypto': 0,
                'vehicles': 0,
                'other_assets': 0
            },
            'liabilities': {
                'car_loan': 0,
                'credit_card': 0,
                'personal_loan': 0,
                'other_liabilities': 0
            },
            'income_expense': {
                'monthly_income': 0,
                'monthly_expense': 0
            }
        }
    return st.session_state.financial_report


def get_asset_labels():
    """Return label dan deskripsi untuk setiap kategori aset."""
    return {
        'cash_savings': (' Kas & Tabungan', 'Uang tunai dan tabungan di rekening'),
        'deposits': (' Deposito', 'Deposito berjangka dan investing fixed income'),
        'stocks': (' Investasi Saham', 'Saham dan mutual fund'),
        'crypto': (' Crypto & Digital Assets', 'Bitcoin, Ethereum, dan crypto lainnya'),
        'vehicles': (' Kendaraan', 'Mobil, motor, dan kendaraan lain'),
        'other_assets': (' Aset Lainnya', 'Properti, perhiasan, barang berharga lain')
    }


def get_liability_labels():
    """Return label dan deskripsi untuk setiap kategori liabilitas."""
    return {
        'car_loan': (' Kredit Kendaraan', 'Kredit mobil dan motor'),
        'credit_card': (' Kartu Kredit', 'Saldo hutang kartu kredit'),
        'personal_loan': (' Pinjaman Pribadi', 'Kredit tanpa agunan dan pinjaman'),
        'other_liabilities': (' Utang Lainnya', 'Cicilan medical, education, dll')
    }


# ============================================================================
# 2. PERHITUNGAN FINANCIAL METRICS
# ============================================================================

def calculate_financial_metrics(assets, liabilities, monthly_income, monthly_expense):
    """
    Hitung semua financial metrics secara otomatis.
    
    Args:
        assets (dict): Kamus aset dengan key & values
        liabilities (dict): Kamus liabilitas dengan key & values
        monthly_income (float): Pendapatan bulanan
        monthly_expense (float): Pengeluaran bulanan
    
    Returns:
        dict: Dictionary berisi semua metrics terkomputasi
    """
    # Total
    total_assets = sum(assets.values())
    total_liabilities = sum(liabilities.values())
    
    # Net Worth
    net_worth = total_assets - total_liabilities
    
    # Cash Flow
    cash_flow = monthly_income - monthly_expense
    
    # Ratios
    savings_ratio = (assets['cash_savings'] / monthly_income * 100) if monthly_income > 0 else 0
    expense_ratio = (monthly_expense / monthly_income * 100) if monthly_income > 0 else 0
    debt_to_asset = (total_liabilities / total_assets * 100) if total_assets > 0 else 0
    debt_to_income = (total_liabilities / (monthly_income * 12) * 100) if monthly_income > 0 else 0
    
    return {
        'total_assets': total_assets,
        'total_liabilities': total_liabilities,
        'net_worth': net_worth,
        'cash_flow': cash_flow,
        'savings_ratio': savings_ratio,
        'expense_ratio': expense_ratio,
        'debt_to_asset': debt_to_asset,
        'debt_to_income': debt_to_income,
        'monthly_income': monthly_income,
        'monthly_expense': monthly_expense
    }


# ============================================================================
# 3. VISUALISASI CHARTS
# ============================================================================

def create_asset_distribution_pie(assets):
    """Create pie chart untuk distribusi aset."""
    asset_labels = get_asset_labels()
    
    # Filter aset yang memiliki nilai > 0
    labels = []
    values = []
    for key, value in assets.items():
        if value > 0:
            label, _ = asset_labels[key]
            labels.append(label)
            values.append(value)
    
    if not values:
        return None
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.3,  # Donut chart
        marker=dict(
            colors=['#2ecc71', '#3498db', '#e74c3c', '#f39c12', '#9b59b6', '#1abc9c']
        ),
        textinfo='label+percent',
        hovertemplate='<b>%{label}</b><br>Rp %{value:,.0f}<extra></extra>'
    )])
    
    fig.update_layout(
        title=' Distribusi Aset',
        height=400,
        showlegend=True
    )
    
    return fig


def create_liability_distribution_pie(liabilities):
    """Create pie chart untuk distribusi liabilitas."""
    liability_labels = get_liability_labels()
    
    # Filter liabilitas yang memiliki nilai > 0
    labels = []
    values = []
    for key, value in liabilities.items():
        if value > 0:
            label, _ = liability_labels[key]
            labels.append(label)
            values.append(value)
    
    if not values:
        return None
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.3,  # Donut chart
        marker=dict(
            colors=['#e74c3c', '#f39c12', '#e67e22', '#c0392b']
        ),
        textinfo='label+percent',
        hovertemplate='<b>%{label}</b><br>Rp %{value:,.0f}<extra></extra>'
    )])
    
    fig.update_layout(
        title=' Distribusi Liabilitas',
        height=400,
        showlegend=True
    )
    
    return fig


def create_net_worth_comparison_bar(metrics):
    """Create bar chart perbandingan aset vs liabilitas."""
    data = [
        go.Bar(
            x=['Aset', 'Liabilitas', 'Net Worth'],
            y=[metrics['total_assets'], metrics['total_liabilities'], metrics['net_worth']],
            marker=dict(
                color=['#2ecc71', '#e74c3c', '#3498db'],
                opacity=0.8
            ),
            text=[f"Rp {v/1e6:.1f}M" for v in [metrics['total_assets'], metrics['total_liabilities'], metrics['net_worth']]],
            textposition='auto',
            hovertemplate='<b>%{x}</b><br>Rp %{y:,.0f}<extra></extra>'
        )
    ]
    
    fig = go.Figure(data=data)
    fig.update_layout(
        title=' Perbandingan Aset vs Liabilitas vs Net Worth',
        xaxis_title='Kategori',
        yaxis_title='Jumlah (Rp)',
        height=400,
        showlegend=False,
        hovermode='x unified'
    )
    
    return fig


def create_cash_flow_bar(metrics):
    """Create bar chart untuk cash flow (income vs expense)."""
    fig = go.Figure(data=[
        go.Bar(
            x=['Pendapatan', 'Pengeluaran', 'Surplus/Defisit'],
            y=[metrics['monthly_income'], metrics['monthly_expense'], metrics['cash_flow']],
            marker=dict(
                color=['#2ecc71', '#e74c3c', '#3498db' if metrics['cash_flow'] >= 0 else '#e74c3c'],
                opacity=0.8
            ),
            text=[f"Rp {v/1e6:.2f}M" for v in [metrics['monthly_income'], metrics['monthly_expense'], metrics['cash_flow']]],
            textposition='auto',
            hovertemplate='<b>%{x}</b><br>Rp %{y:,.0f}<extra></extra>'
        )
    ])
    
    fig.update_layout(
        title=' Arus Kas Bulanan (Cash Flow)',
        xaxis_title='Kategori',
        yaxis_title='Jumlah (Rp)',
        height=400,
        showlegend=False,
        hovermode='x unified'
    )
    
    return fig


# ============================================================================
# 4. ANALISA OTOMATIS (NARRATIVE ANALYSIS)
# ============================================================================

def analyze_financial_health(metrics):
    """
    Analisa kesehatan finansial berdasarkan metrics.
    Return naratif analisa dalam bahasa Indonesia.
    
    Args:
        metrics (dict): Dictionary hasil calculate_financial_metrics
    
    Returns:
        tuple: (overall_health, analysis_text, recommendations)
    """
    analysis_points = []
    
    # Net Worth Analysis
    net_worth = metrics['net_worth']
    if net_worth > 0:
        analysis_points.append(f" Net Worth Positif: Rp {net_worth:,.0f}")
        health_score = 1  # Positive
    else:
        analysis_points.append(f" Net Worth Negatif: Rp {net_worth:,.0f}")
        health_score = -1  # Negative
    
    # Debt to Asset Ratio
    debt_to_asset = metrics['debt_to_asset']
    if debt_to_asset < 30:
        analysis_points.append(f" Debt to Asset Ratio: {debt_to_asset:.1f}% (Sehat)")
    elif debt_to_asset < 50:
        analysis_points.append(f" Debt to Asset Ratio: {debt_to_asset:.1f}% (Perlu Perhatian)")
        health_score = 0 if health_score > 0 else -1
    else:
        analysis_points.append(f" Debt to Asset Ratio: {debt_to_asset:.1f}% (Tinggi)")
        health_score = -1
    
    # Cash Flow Analysis
    cash_flow = metrics['cash_flow']
    if cash_flow > 0:
        analysis_points.append(f" Cash Flow Positif: Rp {cash_flow:,.0f} per bulan")
    else:
        analysis_points.append(f" Cash Flow Negatif: Rp {-cash_flow:,.0f} per bulan")
        health_score = -1
    
    # Savings Ratio
    savings_ratio = metrics['savings_ratio']
    if savings_ratio >= 20:
        analysis_points.append(f" Savings Ratio: {savings_ratio:.1f}% (Excellent)")
    elif savings_ratio >= 10:
        analysis_points.append(f" Savings Ratio: {savings_ratio:.1f}% (Baik)")
    elif savings_ratio >= 5:
        analysis_points.append(f" Savings Ratio: {savings_ratio:.1f}% (Perlu Ditingkatkan)")
    else:
        analysis_points.append(f" Savings Ratio: {savings_ratio:.1f}% (Sangat Rendah)")
    
    # Debt to Income Ratio
    debt_to_income = metrics['debt_to_income']
    if debt_to_income < 30:
        analysis_points.append(f" Debt to Income Ratio: {debt_to_income:.1f}% (Aman)")
    elif debt_to_income < 50:
        analysis_points.append(f" Debt to Income Ratio: {debt_to_income:.1f}% (Moderat)")
    else:
        analysis_points.append(f" Debt to Income Ratio: {debt_to_income:.1f}% (Tinggi)")
        health_score = -1
    
    # Determine overall health
    if health_score > 0:
        overall_health = ' SEHAT'
    elif health_score == 0:
        overall_health = ' PERLU PERHATIAN'
    else:
        overall_health = ' RISIKO TINGGI'
    
    # Build recommendation
    recommendations = []
    
    if debt_to_asset > 50:
        recommendations.append(" Prioritaskan pengurangan utang - rasio utang terhadap aset terlalu tinggi")
    
    if cash_flow < 0:
        recommendations.append(" Sesuaikan pengeluaran - cash flow negatif harus segera ditangani")
    
    if savings_ratio < 10:
        recommendations.append(" Tingkatkan tabungan - target minimal 10% dari pendapatan bulanan")
    
    if debt_to_income > 50:
        recommendations.append(" Cicilan utang melebihi 50% dari pendapatan - buatkan rencana debt paydown")
    
    if not recommendations:
        recommendations.append(" Pertahankan manajemen keuangan saat ini - kondisi finansial sehat")
    
    # Build full analysis text
    analysis_text = "\n".join([f" {point}" for point in analysis_points])
    recommendations_text = "\n".join([f" {rec}" for rec in recommendations])
    
    return overall_health, analysis_text, recommendations_text


# ============================================================================
# 5. UI COMPONENTS
# ============================================================================

def display_financial_report_kpis(metrics, format_currency_func):
    """
    Display 4 KPI cards untuk financial report.
    
    Args:
        metrics (dict): Dictionary hasil calculate_financial_metrics
        format_currency_func (callable): Fungsi untuk format currency
    """
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            " Total Aset",
            format_currency_func(metrics['total_assets']),
            delta=f"Rp {metrics['total_assets']/1e6:.1f}M",
            delta_color="normal"
        )
    
    with col2:
        st.metric(
            " Total Liabilitas",
            format_currency_func(metrics['total_liabilities']),
            delta=f"Rp {metrics['total_liabilities']/1e6:.1f}M",
            delta_color="inverse"
        )
    
    with col3:
        st.metric(
            " Net Worth",
            format_currency_func(metrics['net_worth']),
            delta="Positif" if metrics['net_worth'] >= 0 else "Negatif",
            delta_color="normal" if metrics['net_worth'] >= 0 else "inverse"
        )
    
    with col4:
        st.metric(
            " Cash Surplus",
            format_currency_func(metrics['cash_flow']),
            delta="Positif" if metrics['cash_flow'] >= 0 else "Defisit",
            delta_color="normal" if metrics['cash_flow'] >= 0 else "inverse"
        )


def display_asset_input_section(assets):
    """
    Display expandable section untuk input aset.
    
    Args:
        assets (dict): Dictionary aset (will be modified)
    
    Returns:
        dict: Updated assets dictionary
    """
    with st.expander(" Input Data Aset", expanded=False):
        asset_labels = get_asset_labels()
        
        col1, col2 = st.columns(2)
        keys = list(assets.keys())
        
        for idx, (key, value) in enumerate(assets.items()):
            label, description = asset_labels[key]
            col = col1 if idx % 2 == 0 else col2
            
            with col:
                assets[key] = st.number_input(
                    label,
                    min_value=0,
                    value=value,
                    step=100000,
                    help=description,
                    key=f"asset_{key}"
                )
    
    return assets


def display_liability_input_section(liabilities):
    """
    Display expandable section untuk input liabilitas.
    
    Args:
        liabilities (dict): Dictionary liabilitas (will be modified)
    
    Returns:
        dict: Updated liabilities dictionary
    """
    with st.expander(" Input Data Liabilitas", expanded=False):
        liability_labels = get_liability_labels()
        
        col1, col2 = st.columns(2)
        
        for idx, (key, value) in enumerate(liabilities.items()):
            label, description = liability_labels[key]
            col = col1 if idx % 2 == 0 else col2
            
            with col:
                liabilities[key] = st.number_input(
                    label,
                    min_value=0,
                    value=value,
                    step=100000,
                    help=description,
                    key=f"liability_{key}"
                )
    
    return liabilities


def generate_financial_report(assets, liabilities, monthly_income, monthly_expense, format_currency_func):
    """
    Generate complete financial report dengan semua visualisasi dan analisa.
    
    Args:
        assets (dict): Dictionary aset
        liabilities (dict): Dictionary liabilitas
        monthly_income (float): Pendapatan bulanan
        monthly_expense (float): Pengeluaran bulanan
        format_currency_func (callable): Fungsi format currency
    """
    # Calculate metrics
    metrics = calculate_financial_metrics(assets, liabilities, monthly_income, monthly_expense)
    
    # Display KPIs
    st.subheader(" Ringkasan Keuangan")
    display_financial_report_kpis(metrics, format_currency_func)
    
    # Display analysis
    overall_health, analysis_text, recommendations_text = analyze_financial_health(metrics)
    
    # Health Status dengan container
    if ' SEHAT' in overall_health:
        status_color = 'green'
    elif ' PERLU PERHATIAN' in overall_health:
        status_color = 'orange'
    else:
        status_color = 'red'
    
    st.markdown(f"""
    <div style='
        background-color: {"#d4edda" if status_color == "green" else "#fff3cd" if status_color == "orange" else "#f8d7da"};
        border-left: 5px solid {"#28a745" if status_color == "green" else "#ffc107" if status_color == "orange" else "#dc3545"};
        padding: 20px;
        border-radius: 8px;
        margin: 20px 0;
    '>
        <h3 style='margin-top: 0; color: {"#155724" if status_color == "green" else "#856404" if status_color == "orange" else "#721c24"}'>
             Analisa Kesehatan Finansial
        </h3>
        <h2 style='margin: 10px 0; color: {"#155724" if status_color == "green" else "#856404" if status_color == "orange" else "#721c24"}'>
            {overall_health}
        </h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Metrics breakdown dengan tabs
    tab1, tab2 = st.tabs([" Kondisi Keuangan", " Rekomendasi"])
    
    with tab1:
        st.markdown("### Detail Analisa")
        # Parse analysis points dan display lebih terstruktur
        points = analysis_text.split('\n')
        for point in points:
            if point.strip():
                st.markdown(point)
    
    with tab2:
        st.markdown("### Langkah-langkah yang Disarankan")
        recommendations = recommendations_text.split('\n')
        for rec in recommendations:
            if rec.strip():
                st.markdown(rec)
    
    st.markdown("---")
    st.subheader(" Visualisasi Aset & Liabilitas")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("** Distribusi Aset**")
        fig_assets = create_asset_distribution_pie(assets)
        if fig_assets:
            st.plotly_chart(fig_assets, use_container_width=True)
        else:
            st.info("Tidak ada data aset untuk ditampilkan")
    
    with col2:
        st.markdown("** Distribusi Liabilitas**")
        fig_liabilities = create_liability_distribution_pie(liabilities)
        if fig_liabilities:
            st.plotly_chart(fig_liabilities, use_container_width=True)
        else:
            st.info("Tidak ada data liabilitas untuk ditampilkan")
    
    st.markdown("")
    st.markdown("** Perbandingan Aset vs Liabilitas**")
    st.plotly_chart(create_net_worth_comparison_bar(metrics), use_container_width=True)
    
    st.markdown("** Arus Kas Bulanan**")
    st.plotly_chart(create_cash_flow_bar(metrics), use_container_width=True)
    
    # Detailed metrics table
    st.markdown("---")
    st.subheader(" Tabel Metrik Keuangan")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Metrics Utama:**")
        metrics_main = {
            'Metrik': [
                'Total Aset',
                'Total Liabilitas',
                'Net Worth',
                'Cash Flow Bulanan'
            ],
            'Nilai': [
                format_currency_func(metrics['total_assets']),
                format_currency_func(metrics['total_liabilities']),
                format_currency_func(metrics['net_worth']),
                format_currency_func(metrics['cash_flow'])
            ]
        }
        metrics_df1 = pd.DataFrame(metrics_main)
        st.dataframe(metrics_df1, use_container_width=True, hide_index=True)
    
    with col2:
        st.markdown("**Rasio Finansial:**")
        metrics_ratio = {
            'Metrik': [
                'Savings Ratio',
                'Expense Ratio',
                'Debt to Asset',
                'Debt to Income'
            ],
            'Nilai': [
                f"{metrics['savings_ratio']:.2f}%",
                f"{metrics['expense_ratio']:.2f}%",
                f"{metrics['debt_to_asset']:.2f}%",
                f"{metrics['debt_to_income']:.2f}%"
            ]
        }
        metrics_df2 = pd.DataFrame(metrics_ratio)
        st.dataframe(metrics_df2, use_container_width=True, hide_index=True)

    # Return analysis data so caller can save it if needed
    return {
        'metrics': metrics,
        'overall_health': overall_health,
        'analysis_text': analysis_text,
        'recommendations_text': recommendations_text,
        'generated_at': datetime.now().isoformat()
    }

