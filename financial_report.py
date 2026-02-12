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
    
    # Ratios (% calculation)
    savings_ratio = (cash_flow / monthly_income * 100) if monthly_income > 0 else 0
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


def analyze_financial_health(metrics):
    """
    Analisa kesehatan finansial berdasarkan metrics dan buat rekomendasi.
    """
    net_worth = metrics['net_worth']
    savings_ratio = metrics['savings_ratio']
    debt_to_asset = metrics['debt_to_asset']
    
    # Determine health status
    if net_worth > 0 and savings_ratio >= 10 and debt_to_asset < 30:
        overall_health = " SEHAT"
    elif net_worth > 0 and debt_to_asset < 50:
        overall_health = " PERLU PERHATIAN"
    else:
        overall_health = " RISIKO TINGGI"
    
    # Analysis text
    analysis_text = f"""
- **Net Worth:** {metrics['net_worth']:,.0f} (Total Aset - Total Liabilitas)
- **Savings Ratio:** {metrics['savings_ratio']:.1f}% dari pendapatan bulanan
- **Debt to Asset:** {metrics['debt_to_asset']:.1f}% (Persentase utang terhadap aset)
- **Monthly Cash Flow:** {metrics['cash_flow']:,.0f}
    """
    
    # Recommendations
    if savings_ratio < 10:
        rec1 = "-  Tingkatkan tabungan minimal 10-20% dari pendapatan"
    else:
        rec1 = "-  Tabungan sudah cukup baik, pertahankan dan tingkatkan"
    
    if debt_to_asset > 50:
        rec2 = "-  Prioritaskan pembayaran utang untuk mengurangi rasio"
    elif debt_to_asset > 30:
        rec2 = "-  Monitor tingkat utang, batasi hutang baru"
    else:
        rec2 = "-  Rasio utang sehat, bisa pertimbangkan investasi"
    
    if net_worth <= 0:
        rec3 = "-  Liabilitas lebih besar dari aset, prioritaskan melunasi hutang"
    else:
        rec3 = "-  Net worth positif, lanjutkan strategi keuangan"
    
    recommendations_text = f"""
{rec1}
{rec2}
{rec3}
-  Diversifikasi investasi untuk pertumbuhan jangka panjang
    """
    
    return overall_health, analysis_text, recommendations_text


# ============================================================================
# 3. VISUALISASI
# ============================================================================

def create_asset_distribution_pie(assets):
    """Create pie chart untuk distribusi aset."""
    labels = []
    values = []
    asset_labels = get_asset_labels()
    
    for key, value in assets.items():
        if value > 0:
            label, _ = asset_labels.get(key, (key, ''))
            labels.append(label)
            values.append(value)
    
    if not labels:
        return None
    
    fig = go.Figure(data=[go.Pie(labels=labels, values=values)])
    fig.update_layout(title="Distribusi Aset", height=400)
    return fig


def create_liability_distribution_pie(liabilities):
    """Create pie chart untuk distribusi liabilitas."""
    labels = []
    values = []
    liability_labels = get_liability_labels()
    
    for key, value in liabilities.items():
        if value > 0:
            label, _ = liability_labels.get(key, (key, ''))
            labels.append(label)
            values.append(value)
    
    if not labels:
        return None
    
    fig = go.Figure(data=[go.Pie(labels=labels, values=values)])
    fig.update_layout(title="Distribusi Liabilitas", height=400)
    return fig


def create_net_worth_comparison_bar(metrics):
    """Create bar chart perbandingan aset vs liabilitas."""
    fig = go.Figure(data=[
        go.Bar(name='Total Aset', x=['Posisi Keuangan'], y=[metrics['total_assets']], marker_color='green'),
        go.Bar(name='Total Liabilitas', x=['Posisi Keuangan'], y=[metrics['total_liabilities']], marker_color='red'),
        go.Bar(name='Net Worth', x=['Posisi Keuangan'], y=[metrics['net_worth']], marker_color='blue')
    ])
    fig.update_layout(
        title="Perbandingan Aset vs Liabilitas vs Net Worth",
        barmode='group',
        height=400
    )
    return fig


def create_cash_flow_bar(metrics):
    """Create bar chart untuk cash flow."""
    fig = go.Figure(data=[
        go.Bar(name='Pemasukan', x=['Bulanan'], y=[metrics['monthly_income']], marker_color='green'),
        go.Bar(name='Pengeluaran', x=['Bulanan'], y=[metrics['monthly_expense']], marker_color='red'),
        go.Bar(name='Surplus/Defisit', x=['Bulanan'], y=[metrics['cash_flow']], marker_color='blue')
    ])
    fig.update_layout(
        title="Arus Kas Bulanan",
        barmode='group',
        height=400
    )
    return fig


# ============================================================================
# 4. INPUT SECTIONS
# ============================================================================

def display_asset_input_section(assets):
    """Display input section untuk aset."""
    st.subheader(" Aset Anda")
    
    with st.expander("Klik untuk input nilai aset", expanded=False):
        asset_labels = get_asset_labels()
        
        for key, value in assets.items():
            label, description = asset_labels.get(key, (key, ''))
            col1, col2 = st.columns([2, 1])
            
            with col1:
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
    """Display input section untuk liabilitas."""
    st.subheader(" Liabilitas Anda")
    
    with st.expander("Klik untuk input nilai liabilitas", expanded=False):
        liability_labels = get_liability_labels()
        
        for key, value in liabilities.items():
            label, description = liability_labels.get(key, (key, ''))
            col1, col2 = st.columns([2, 1])
            
            with col1:
                liabilities[key] = st.number_input(
                    label,
                    min_value=0,
                    value=value,
                    step=100000,
                    help=description,
                    key=f"liability_{key}"
                )
    
    return liabilities


def generate_financial_report(
    assets,
    liabilities,
    monthly_income,
    monthly_expense,
    format_currency_func,
    period_month=None,
    period_year=None
):
    """
    Generate complete financial report dalam format profesional.
    
    Args:
        assets (dict): Dictionary aset
        liabilities (dict): Dictionary liabilitas
        monthly_income (float): Pendapatan bulanan
        monthly_expense (float): Pengeluaran bulanan
        format_currency_func (callable): Fungsi format currency
        period_month (str, optional): Nama bulan periode sesuai input user
        period_year (int, optional): Tahun periode sesuai input user
    """
    # Calculate metrics
    metrics = calculate_financial_metrics(assets, liabilities, monthly_income, monthly_expense)
    
    # Get current date
    today = datetime.now()
    date_str = today.strftime("%d %B %Y")
    # Use periode dari input user; fallback ke bulan/tahun saat ini
    month_names = [
        "Januari", "Februari", "Maret", "April", "Mei", "Juni",
        "Juli", "Agustus", "September", "Oktober", "November", "Desember"
    ]
    resolved_month = period_month if period_month else month_names[today.month - 1]
    resolved_year = int(period_year) if period_year else today.year
    period_str = f"{resolved_month} {resolved_year}"
    
    # Get username from session state
    username = st.session_state.get('username', 'Pengguna')
    
    # ============================================================
    # HEADER LAPORAN
    # ============================================================
    st.markdown("""
    <div style='text-align: center; margin-bottom: 30px;'>
        <h1 style='color: #1f77b4; margin-bottom: 10px;'> LAPORAN KEUANGAN PERSONAL</h1>
        <p style='font-size: 1.1em; color: #666;'>Professional Financial Report</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Header Info
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"**Nama:** {username}")
    with col2:
        st.markdown(f"**Periode:** {period_str}")
    with col3:
        st.markdown("**Mata Uang:** Rupiah (IDR)")
    
    st.markdown("---")
    
    # ============================================================
    # 1. LAPORAN POSISI KEUANGAN (NERACA PERSONAL)
    # ============================================================
    st.markdown(f"## 1 Laporan Posisi Keuangan (Neraca Personal)\n**Per {date_str}**")
    
    # A. Aset
    st.markdown("### A. Aset (Kekayaan)")
    asset_labels = get_asset_labels()
    asset_data = []
    for key, value in assets.items():
        label, desc = asset_labels.get(key, (key, ''))
        name = label.split(' ', 1)[1] if ' ' in label else label
        asset_data.append({
            'Jenis Aset': name,
            'Nilai (Rp)': format_currency_func(value)
        })
    
    asset_data.append({
        'Jenis Aset': '**Total Aset**',
        'Nilai (Rp)': f"**{format_currency_func(metrics['total_assets'])}**"
    })
    
    df_assets = pd.DataFrame(asset_data)
    st.dataframe(df_assets, use_container_width=True, hide_index=True)
    
    # B. Liabilitas
    st.markdown("### B. Liabilitas (Kewajiban)")
    liability_labels = get_liability_labels()
    liability_data = []
    for key, value in liabilities.items():
        label, desc = liability_labels.get(key, (key, ''))
        name = label.split(' ', 1)[1] if ' ' in label else label
        liability_data.append({
            'Jenis Utang': name,
            'Nilai (Rp)': format_currency_func(value)
        })
    
    liability_data.append({
        'Jenis Utang': '**Total Liabilitas**',
        'Nilai (Rp)': f"**{format_currency_func(metrics['total_liabilities'])}**"
    })
    
    df_liabilities = pd.DataFrame(liability_data)
    st.dataframe(df_liabilities, use_container_width=True, hide_index=True)
    
    # C. Kekayaan Bersih
    st.markdown("### C. Kekayaan Bersih (Net Worth)")
    net_worth_value = metrics['net_worth']
    net_worth_color = '#28a745' if net_worth_value >= 0 else '#dc3545'
    st.markdown(f"""
    <div style='
        background-color: {"#d4edda" if net_worth_value >= 0 else "#f8d7da"};
        border-left: 5px solid {net_worth_color};
        padding: 15px;
        border-radius: 8px;
    '>
        <p style='margin: 0; color: {net_worth_color};'>
            <strong>Total Aset  Total Liabilitas = {format_currency_func(net_worth_value)}</strong>
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ============================================================
    # 2. LAPORAN ARUS KAS PERSONAL
    # ============================================================
    st.markdown(f"## 2 Laporan Arus Kas Personal\n**Periode {period_str}**")
    
    # A. Arus Kas Masuk
    st.markdown("### A. Arus Kas Masuk")
    income_data = [
        {'Sumber': 'Gaji / Pendapatan Utama', 'Nilai (Rp)': format_currency_func(monthly_income * 12)},
        {'Sumber': 'Freelance / Bisnis Sampingan', 'Nilai (Rp)': format_currency_func(0)},
        {'Sumber': 'Dividen & Bunga', 'Nilai (Rp)': format_currency_func(0)},
        {'Sumber': '**Total Pemasukan**', 'Nilai (Rp)': f"**{format_currency_func(monthly_income * 12)}**"},
    ]
    df_income = pd.DataFrame(income_data)
    st.dataframe(df_income, use_container_width=True, hide_index=True)
    
    # B. Arus Kas Keluar
    st.markdown("### B. Arus Kas Keluar")
    expense_data = [
        {'Pengeluaran': 'Kebutuhan Harian (Makanan, dll)', 'Nilai (Rp)': format_currency_func(monthly_expense * 12 * 0.35)},
        {'Pengeluaran': 'Sewa / Tempat Tinggal', 'Nilai (Rp)': format_currency_func(monthly_expense * 12 * 0.25)},
        {'Pengeluaran': 'Transportasi', 'Nilai (Rp)': format_currency_func(monthly_expense * 12 * 0.15)},
        {'Pengeluaran': 'Cicilan Utang', 'Nilai (Rp)': format_currency_func(metrics['total_liabilities'] / 12)},
        {'Pengeluaran': 'Hiburan & Lifestyle', 'Nilai (Rp)': format_currency_func(monthly_expense * 12 * 0.15)},
        {'Pengeluaran': 'Asuransi & Kesehatan', 'Nilai (Rp)': format_currency_func(monthly_expense * 12 * 0.10)},
        {'Pengeluaran': '**Total Pengeluaran**', 'Nilai (Rp)': f"**{format_currency_func(monthly_expense * 12)}**"},
    ]
    df_expense = pd.DataFrame(expense_data)
    st.dataframe(df_expense, use_container_width=True, hide_index=True)
    
    # C. Surplus / Defisit Kas
    st.markdown("### C. Surplus / Defisit Kas")
    cash_flow = metrics['cash_flow'] * 12
    cash_flow_color = '#28a745' if cash_flow >= 0 else '#dc3545'
    cash_flow_type = 'Surplus' if cash_flow >= 0 else 'Defisit'
    st.markdown(f"""
    <div style='
        background-color: {"#d4edda" if cash_flow >= 0 else "#f8d7da"};
        border-left: 5px solid {cash_flow_color};
        padding: 15px;
        border-radius: 8px;
    '>
        <p style='margin: 0; color: {cash_flow_color};'>
            <strong>{cash_flow_type} Kas: {format_currency_func(abs(cash_flow))}</strong>
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ============================================================
    # 3. LAPORAN LABA RUGI PERSONAL
    # ============================================================
    st.markdown("## 3 Laporan Laba Rugi Personal\n**(Income Statement Personal)**")
    
    income_statement_data = [
        {'Keterangan': 'Total Pemasukan', 'Nilai (Rp)': format_currency_func(monthly_income * 12)},
        {'Keterangan': 'Total Pengeluaran', 'Nilai (Rp)': f"({format_currency_func(monthly_expense * 12)})"},
        {'Keterangan': '**Sisa Pendapatan Bersih**', 'Nilai (Rp)': f"**{format_currency_func(cash_flow)}**"},
    ]
    df_income_stmt = pd.DataFrame(income_statement_data)
    st.dataframe(df_income_stmt, use_container_width=True, hide_index=True)
    
    st.markdown(">  **Catatan:** Pendapatan bersih digunakan untuk tabungan tambahan dan investasi jangka panjang.")
    
    st.markdown("---")
    
    # ============================================================
    # 4. RASIO KEUANGAN PERSONAL
    # ============================================================
    st.markdown("## 4 Rasio Keuangan Personal (Analisis Profesional)")
    
    ratio_data = [
        {
            'Rasio': 'Savings Ratio',
            'Perhitungan': f"{format_currency_func(cash_flow)} / {format_currency_func(monthly_income * 12)}",
            'Hasil': f"{metrics['savings_ratio']:.1f}% ({'Sangat Baik' if metrics['savings_ratio'] >= 20 else 'Cukup Baik' if metrics['savings_ratio'] >= 10 else 'Perlu Ditingkatkan'})"
        },
        {
            'Rasio': 'Debt to Asset Ratio',
            'Perhitungan': f"{format_currency_func(metrics['total_liabilities'])} / {format_currency_func(metrics['total_assets'])}",
            'Hasil': f"{metrics['debt_to_asset']:.1f}% ({'Sehat' if metrics['debt_to_asset'] < 30 else 'Waspada' if metrics['debt_to_asset'] < 50 else 'Risiko Tinggi'})"
        },
        {
            'Rasio': 'Debt Service Ratio',
            'Perhitungan': f"{format_currency_func(metrics['total_liabilities'] / 12)} / {format_currency_func(monthly_income)}",
            'Hasil': f"{metrics['debt_to_income']:.1f}% ({'Aman' if metrics['debt_to_income'] < 30 else 'Waspada' if metrics['debt_to_income'] < 50 else 'Risiko'})"
        },
    ]
    df_ratios = pd.DataFrame(ratio_data)
    st.dataframe(df_ratios, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # ============================================================
    # 5. CATATAN KEUANGAN
    # ============================================================
    st.markdown("## 5 Catatan Keuangan (Notes)")
    
    # Determine health status
    overall_health, analysis_text, recommendations_text = analyze_financial_health(metrics)
    
    health_status = ' Sehat dan Stabil' if '' in overall_health else ' Perlu Perhatian' if '' in overall_health else ' Risiko Tinggi'
    
    notes = f"""
**Kondisi Keuangan Personal:**
- Kondisi keuangan personal berada dalam kategori {health_status}.
- Rasio utang masih dalam batas {'aman (<30%)' if metrics['debt_to_asset'] < 30 else 'waspada (30-50%)'}.
- Disarankan meningkatkan rasio tabungan ke minimal 20% per tahun.
- Perlu diversifikasi investasi agar risiko lebih terkontrol.

**Analisa Detail:**
{analysis_text}

**Rekomendasi Tindakan:**
{recommendations_text}
    """
    
    st.markdown(notes)
    
    st.markdown("---")
    
    # Visualisasi
    st.markdown("##  Visualisasi & Grafik")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("** Distribusi Aset**")
        fig_assets = create_asset_distribution_pie(assets)
        if fig_assets:
            st.plotly_chart(fig_assets, use_container_width=True)
    
    with col2:
        st.markdown("** Distribusi Liabilitas**")
        fig_liabilities = create_liability_distribution_pie(liabilities)
        if fig_liabilities:
            st.plotly_chart(fig_liabilities, use_container_width=True)
    
    st.markdown("** Perbandingan Aset vs Liabilitas**")
    st.plotly_chart(create_net_worth_comparison_bar(metrics), use_container_width=True)
    
    st.markdown("** Arus Kas**")
    st.plotly_chart(create_cash_flow_bar(metrics), use_container_width=True)
    
    # Return analysis data
    return {
        'metrics': metrics,
        'overall_health': overall_health,
        'analysis_text': analysis_text,
        'recommendations_text': recommendations_text,
        'generated_at': datetime.now().isoformat()
    }

