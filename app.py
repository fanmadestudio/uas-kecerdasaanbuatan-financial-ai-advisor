"""
Laporan Keuangan Personal
Sistem Manajemen Keuangan Pribadi dengan Analisis Net Worth dan Cash Flow

Fitur:
- Tracking Aset & Liabilitas
- Perhitungan Net Worth otomatis
- Analisis Cash Flow
- Visualisasi profesional
- Rekomendasi finansial
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import hashlib
import json
import os
import re
import time
from datetime import datetime
from financial_report import (
    initialize_financial_data,
    display_asset_input_section,
    display_liability_input_section,
    generate_financial_report
)
from expert_system import diagnose_financial_health
from ml_model import (
    train_financial_model,
    predict_financial_status,
    FinancialMLModel,
    get_hybrid_decision
)

# ============================================================================
# SESSION TIMEOUT CONFIGURATION
# ============================================================================
SESSION_TIMEOUT_MINUTES = 30  # 30 minutes timeout
SESSION_TIMEOUT_SECONDS = SESSION_TIMEOUT_MINUTES * 60
MONTH_OPTIONS = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]


def check_session_timeout():
    """Check if user session has timed out (30 minutes of inactivity)."""
    if st.session_state.get('logged_in', False):
        current_time = time.time()
        last_activity = st.session_state.get('last_activity_time', current_time)
        
        # Calculate inactivity duration
        inactivity_seconds = current_time - last_activity
        
        if inactivity_seconds > SESSION_TIMEOUT_SECONDS:
            # Session timeout - force logout
            # Remove persistent session token if present
            try:
                params = st.experimental_get_query_params()
                auth_token = params.get('auth', [None])[0]
                if auth_token:
                    remove_session_token(auth_token)
                    # clear query params
                    st.experimental_set_query_params()
            except Exception:
                pass

            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.show_admin = False
            st.session_state.show_about = False
            st.session_state.show_tutorial = False
            st.session_state.show_history = False
            st.session_state.show_info_popup = True
            st.session_state.session_timeout_message = True
            st.rerun()
        else:
            # Update last activity time
            st.session_state.last_activity_time = current_time


# Page configuration
st.set_page_config(
    page_title="AI Financial Advisor",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-title {
        color: #1f77b4;
        text-align: center;
        font-size: 2.5em;
        margin-bottom: 10px;
    }
    .subtitle {
        text-align: center;
        color: #666;
        margin-bottom: 30px;
    }
    .login-container {
        max-width: 400px;
        margin: 80px auto;
        padding: 40px;
        border-radius: 10px;
        background-color: #f8f9fa;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    .info-modal {
        position: fixed;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        background-color: white;
        padding: 30px;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
        z-index: 9999;
        max-width: 500px;
        width: 90%;
        border-left: 5px solid #1f77b4;
    }
    .info-modal-overlay {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(0, 0, 0, 0.5);
        z-index: 9998;
    }
    .info-modal-header {
        font-size: 1.5em;
        color: #1f77b4;
        margin-bottom: 15px;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .info-modal-content {
        color: #333;
        line-height: 1.6;
        margin-bottom: 20px;
    }
    </style>
""", unsafe_allow_html=True)


# ============================================================================
# JSON PERSISTENCE SYSTEM
# ============================================================================

# File paths untuk JSON storage
DATA_DIR = "data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
FINANCIAL_DATA_FILE = os.path.join(DATA_DIR, "financial_data.json")
SESSIONS_FILE = os.path.join(DATA_DIR, "sessions.json")

# Create data directory if not exists
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)


def save_users_to_json(users_data):
    """Save users database ke JSON file."""
    try:
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(users_data, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        st.error(f"Error saving users data: {str(e)}")
        return False


def load_users_from_json():
    """Load users database dari JSON file."""
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        st.error(f"Error loading users data: {str(e)}")
    return None


def get_user_financial_file(username):
    """Get per-user financial JSON file path."""
    safe_username = re.sub(r'[^a-zA-Z0-9_-]', '_', username)
    return os.path.join(DATA_DIR, f"{safe_username}.json")


def build_default_user_financial_entry():
    """Build default financial entry structure for a user file."""
    now = datetime.now()
    return {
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
        'period_month': MONTH_OPTIONS[now.month - 1],
        'period_year': now.year,
        'analysis_history': [],
        'last_updated': now.isoformat()
    }


def ensure_user_financial_file(username):
    """Ensure a per-user financial JSON file exists and has valid structure."""
    if username == 'admin':
        return True

    template = build_default_user_financial_entry()
    user_file = get_user_financial_file(username)
    needs_write = False
    data = None

    # Try existing per-user file first
    if os.path.exists(user_file):
        try:
            with open(user_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception:
            data = None
            needs_write = True

    # Fallback to legacy shared file
    if not isinstance(data, dict):
        legacy_data = _load_legacy_user_financial_data(username)
        if isinstance(legacy_data, dict):
            data = legacy_data
            needs_write = True
        else:
            data = template
            needs_write = True

    # Normalize structure (fill missing keys)
    if not isinstance(data.get('assets'), dict):
        data['assets'] = {}
        needs_write = True
    if not isinstance(data.get('liabilities'), dict):
        data['liabilities'] = {}
        needs_write = True
    if not isinstance(data.get('analysis_history'), list):
        data['analysis_history'] = []
        needs_write = True

    for k, v in template['assets'].items():
        if k not in data['assets']:
            data['assets'][k] = v
            needs_write = True

    for k, v in template['liabilities'].items():
        if k not in data['liabilities']:
            data['liabilities'][k] = v
            needs_write = True

    if not data.get('period_month'):
        data['period_month'] = template['period_month']
        needs_write = True
    if not data.get('period_year'):
        data['period_year'] = template['period_year']
        needs_write = True
    if not data.get('last_updated'):
        data['last_updated'] = template['last_updated']
        needs_write = True

    if needs_write:
        return _save_user_financial_entry(username, data)
    return True


def ensure_all_user_financial_files(users_db):
    """Ensure every non-admin user has a per-user financial JSON file."""
    if not isinstance(users_db, dict):
        return
    for username in users_db.keys():
        if username != 'admin':
            ensure_user_financial_file(username)


def _load_legacy_user_financial_data(username):
    """Load user data from legacy shared JSON file (for migration fallback)."""
    try:
        if os.path.exists(FINANCIAL_DATA_FILE):
            with open(FINANCIAL_DATA_FILE, 'r', encoding='utf-8') as f:
                all_data = json.load(f)
                data = all_data.get(username)
                if isinstance(data, dict):
                    return data
    except Exception:
        pass
    return None


def _load_user_financial_entry(username):
    """Load a non-admin user's financial entry from per-user JSON file."""
    if username == 'admin':
        return None

    # Ensure file exists before reading
    if not ensure_user_financial_file(username):
        return None

    user_file = get_user_financial_file(username)
    try:
        if os.path.exists(user_file):
            with open(user_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
    except Exception as e:
        st.error(f"Error loading user financial data: {str(e)}")
        return None

    # Legacy migration fallback from shared file
    legacy_data = _load_legacy_user_financial_data(username)
    if isinstance(legacy_data, dict):
        try:
            with open(user_file, 'w', encoding='utf-8') as f:
                json.dump(legacy_data, f, indent=4, ensure_ascii=False)
        except Exception:
            # Ignore migration write failure; still return data in memory
            pass
        return legacy_data

    return None


def _save_user_financial_entry(username, user_entry):
    """Save a non-admin user's financial entry to per-user JSON file."""
    if username == 'admin':
        return False
    try:
        user_file = get_user_financial_file(username)
        with open(user_file, 'w', encoding='utf-8') as f:
            json.dump(user_entry, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        st.error(f"Error saving user financial data: {str(e)}")
        return False


def save_financial_data_to_json(username, financial_data):
    """Save financial data ke JSON file per user."""
    try:
        if username == 'admin':
            return False

        existing_user_data = _load_user_financial_entry(username) or {}
        existing_history = existing_user_data.get('analysis_history', [])

        user_entry = {
            'assets': financial_data.get('assets', {}),
            'liabilities': financial_data.get('liabilities', {}),
            'period_month': financial_data.get('period_month', existing_user_data.get('period_month')),
            'period_year': financial_data.get('period_year', existing_user_data.get('period_year')),
            'analysis_history': existing_history,
            'last_updated': datetime.now().isoformat()
        }

        return _save_user_financial_entry(username, user_entry)
    except Exception as e:
        st.error(f"Error saving financial data: {str(e)}")
        return False


def load_financial_data_from_json(username):
    """Load financial data dari JSON file untuk user."""
    try:
        return _load_user_financial_entry(username)
    except Exception as e:
        st.error(f"Error loading financial data: {str(e)}")
    return None


def save_financial_analysis_to_json(username, analysis_record):
    """Append an analysis record to the user's analysis history in the JSON file."""
    try:
        if username == 'admin':
            return False

        user_entry = _load_user_financial_entry(username) or {}

        # Ensure existing assets/liabilities preserved
        if 'assets' not in user_entry:
            user_entry['assets'] = {}
        if 'liabilities' not in user_entry:
            user_entry['liabilities'] = {}

        # Append analysis history
        history = user_entry.get('analysis_history', [])
        history.append({
            'analysis': analysis_record,
            'saved_at': datetime.now().isoformat()
        })
        user_entry['analysis_history'] = history
        user_entry['last_updated'] = datetime.now().isoformat()

        return _save_user_financial_entry(username, user_entry)
    except Exception as e:
        st.error(f"Error saving analysis: {str(e)}")
        return False


def load_financial_analysis_history(username):
    """Load analysis history dari JSON file untuk user."""
    try:
        if username == 'admin':
            return []
        user_data = _load_user_financial_entry(username) or {}
        history = user_data.get('analysis_history', [])
        if isinstance(history, list):
            return history
    except Exception as e:
        st.error(f"Error loading analysis history: {str(e)}")
    return []


def delete_financial_analysis_by_index(username, history_index):
    """Delete one analysis history record by its original index."""
    try:
        if username == 'admin':
            return False, "Riwayat analisis tidak tersedia untuk akun admin"

        user_entry = _load_user_financial_entry(username) or {}
        history = user_entry.get('analysis_history', [])
        if not isinstance(history, list):
            return False, "Format riwayat analisis tidak valid"

        if history_index < 0 or history_index >= len(history):
            return False, "Index riwayat tidak ditemukan"

        del history[history_index]
        user_entry['analysis_history'] = history
        user_entry['last_updated'] = datetime.now().isoformat()

        if _save_user_financial_entry(username, user_entry):
            return True, "Riwayat analisis berhasil dihapus"
        return False, "Gagal menyimpan perubahan riwayat"
    except Exception as e:
        return False, f"Gagal menghapus riwayat: {str(e)}"


# =====================
# SESSION PERSISTENCE
# =====================
def load_sessions_from_json():
    try:
        if os.path.exists(SESSIONS_FILE):
            with open(SESSIONS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception:
        return {}
    return {}


def save_sessions_to_json(sessions):
    try:
        with open(SESSIONS_FILE, 'w', encoding='utf-8') as f:
            json.dump(sessions, f, indent=4, ensure_ascii=False)
        return True
    except Exception:
        return False


def create_session_token(username, ttl_seconds=SESSION_TIMEOUT_SECONDS):
    # create a simple token and store with expiry
    token_raw = f"{username}:{time.time()}"
    token = hashlib.sha256(token_raw.encode()).hexdigest()
    sessions = load_sessions_from_json()
    sessions[token] = {
        'username': username,
        'expires_at': time.time() + ttl_seconds
    }
    save_sessions_to_json(sessions)
    return token


def validate_session_token(token):
    sessions = load_sessions_from_json()
    entry = sessions.get(token)
    if not entry:
        return None
    if time.time() > entry.get('expires_at', 0):
        # expired -> remove
        try:
            del sessions[token]
            save_sessions_to_json(sessions)
        except Exception:
            pass
        return None
    # extend expiry on validation
    entry['expires_at'] = time.time() + SESSION_TIMEOUT_SECONDS
    sessions[token] = entry
    save_sessions_to_json(sessions)
    return entry.get('username')


def remove_session_token(token):
    sessions = load_sessions_from_json()
    if token in sessions:
        del sessions[token]
        save_sessions_to_json(sessions)
        return True
    return False


# ============================================================================
# LOGIN SYSTEM & USER MANAGEMENT
# ============================================================================

def hash_password(password):
    """Hash password menggunakan SHA256."""
    return hashlib.sha256(password.encode()).hexdigest()


def validate_email(email):
    """Validate format email."""
    return '@' in email and '.' in email.split('@')[1]


def validate_phone(phone):
    """Validate format no telepon (hanya angka, minimal 10 digit)."""
    phone_clean = phone.replace('-', '').replace('+', '').replace(' ', '')
    return phone_clean.isdigit() and len(phone_clean) >= 10


# Database user dengan struktur yang lebih lengkap
# Format: {username: {password_hash, nama, email, phone}}
def load_users_db():
    """Load user database dari JSON file atau initialize dengan default."""
    if 'users_db' not in st.session_state:
        # Try load from JSON
        users_data = load_users_from_json()
        
        if users_data is None:
            # Initialize dengan default users jika file tidak ada
            default_users = {
                'admin': {
                    'password_hash': hash_password('admin123'),
                    'nama': 'Administrator',
                    'email': 'admin@example.com',
                    'phone': '081234567890'
                },
                'user': {
                    'password_hash': hash_password('password123'),
                    'nama': 'Test User',
                    'email': 'user@example.com',
                    'phone': '082345678901'
                },
                'test': {
                    'password_hash': hash_password('test123'),
                    'nama': 'Test Account',
                    'email': 'test@example.com',
                    'phone': '083456789012'
                }
            }
            save_users_to_json(default_users)
            st.session_state.users_db = default_users
        else:
            st.session_state.users_db = users_data

        # Ensure each non-admin user has its own JSON file
        ensure_all_user_financial_files(st.session_state.users_db)
    
    return st.session_state.users_db


def add_user(username, password, nama, email, phone):
    """Tambah user baru ke database dan save ke JSON."""
    users_db = load_users_db()
    
    if username in users_db:
        return False, "Username sudah terdaftar"
    
    if not validate_email(email):
        return False, "Format email tidak valid"
    
    if not validate_phone(phone):
        return False, "No telepon harus minimal 10 digit"
    
    users_db[username] = {
        'password_hash': hash_password(password),
        'nama': nama,
        'email': email,
        'phone': phone
    }
    
    st.session_state.users_db = users_db
    
    # Save ke JSON
    if save_users_to_json(users_db):
        if username != 'admin':
            if not ensure_user_financial_file(username):
                return False, "User berhasil ditambahkan, tetapi gagal membuat file JSON user"
        return True, "User berhasil ditambahkan"
    else:
        return False, "Gagal menyimpan user ke database"


def delete_user(username):
    """Hapus user dari database dan save ke JSON."""
    users_db = load_users_db()
    
    if username == 'admin':
        return False, "User admin tidak bisa dihapus"
    
    if username in users_db:
        del users_db[username]
        st.session_state.users_db = users_db
        
        # Save ke JSON
        if save_users_to_json(users_db):
            return True, "User berhasil dihapus"
        else:
            return False, "Gagal menghapus user dari database"
    
    return False, "User tidak ditemukan"



def show_login_page():
    """Display login page."""
    # Show timeout message if session expired
    if st.session_state.get('session_timeout_message', False):
        st.warning(" Sesi Anda telah berakhir setelah 30 menit tanpa aktivitas. Silakan login kembali.", icon="")
        st.session_state.session_timeout_message = False
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        <div style='text-align: center; margin-top: 80px;'>
            <h1 style='color: #1f77b4; font-size: 2.5em;'></h1>
            <h2 style='color: #333;'>Laporan Keuangan Personal</h2>
            <p style='color: #666; font-size: 1.1em;'>Sistem Manajemen Keuangan Pribadi</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        st.markdown("###  Login")
        
        username = st.text_input(
            "Username",
            placeholder="Masukkan username Anda",
            key="login_username"
        )
        
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Masukkan password Anda",
            key="login_password"
        )
        
        st.markdown("")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            if st.button(" Login", use_container_width=True, type="primary"):
                if username and password:
                    users_db = load_users_db()
                    
                    if username in users_db and users_db[username]['password_hash'] == hash_password(password):
                        # create persistent session token and set in URL so refresh keeps login
                        try:
                            token = create_session_token(username)
                            st.experimental_set_query_params(auth=token)
                        except Exception:
                            token = None

                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.session_state.last_activity_time = time.time()  # Reset activity timer
                        st.success(" Login berhasil!")
                        try:
                            st.experimental_rerun()
                        except Exception:
                            st.rerun()
                    else:
                        st.error(" Username atau password salah")
                else:
                    st.warning(" Mohon isi username dan password")
        
        st.markdown("")
        st.markdown("---")
        st.markdown("""
        <div style='text-align: center; color: #666; font-size: 0.9em; margin-top: 30px;'>
            <p><b> Demo Credentials:</b></p>
            <p>Username: <code>admin</code> | Password: <code>admin123</code></p>
            <p>Username: <code>user</code> | Password: <code>password123</code></p>
            <p>Username: <code>test</code> | Password: <code>test123</code></p>
            <p style='margin-top: 20px; font-size: 0.85em;'> <b>Timeout:</b> Sesi akan berakhir setelah 30 menit tanpa aktivitas</p>
        </div>
        """, unsafe_allow_html=True)


def show_admin_panel():
    """Display admin panel untuk manage user."""
    st.markdown("###  Admin Panel - Manage User")
    st.markdown("---")
    
    # Initialize reset flag
    if 'form_reset' not in st.session_state:
        st.session_state.form_reset = False
    
    # Clear form fields if reset flag is set
    if st.session_state.form_reset:
        for key in ['new_username', 'new_email', 'new_password', 'new_phone', 'new_nama']:
            if key in st.session_state:
                del st.session_state[key]
        st.session_state.form_reset = False
    
    tab1, tab2 = st.tabs([" Tambah User", " Daftar User"])
    
    with tab1:
        st.markdown("#### Tambah User Baru")
        
        col1, col2 = st.columns(2)
        
        with col1:
            new_username = st.text_input(
                "Username Baru",
                placeholder="contoh: budi123",
                key="new_username"
            )
            new_email = st.text_input(
                "Email",
                placeholder="contoh: budi@example.com",
                key="new_email"
            )
        
        with col2:
            new_password = st.text_input(
                "Password",
                type="password",
                placeholder="Minimal 6 karakter",
                key="new_password"
            )
            new_phone = st.text_input(
                "No Telepon",
                placeholder="contoh: 081234567890",
                key="new_phone"
            )
        
        new_nama = st.text_input(
            "Nama Lengkap",
            placeholder="Masukkan nama lengkap",
            key="new_nama"
        )
        
        st.markdown("")
        
        col_add, col_reset = st.columns(2)
        
        with col_add:
            if st.button(" Tambah User", use_container_width=True, type="primary"):
                if not all([new_username, new_password, new_nama, new_email, new_phone]):
                    st.error(" Semua field harus diisi")
                elif len(new_password) < 6:
                    st.error(" Password minimal 6 karakter")
                else:
                    success, message = add_user(new_username, new_password, new_nama, new_email, new_phone)
                    if success:
                        st.success(f" {message}")
                        st.session_state.form_reset = True
                        st.rerun()
                    else:
                        st.error(f" {message}")
        
        with col_reset:
            if st.button(" Reset Form", use_container_width=True, type="secondary"):
                st.session_state.form_reset = True
                st.rerun()
    
    with tab2:
        st.markdown("#### Daftar User Terdaftar")
        
        users_db = load_users_db()
        
        if users_db:
            # Prepare data untuk display
            user_data = []
            for username, details in users_db.items():
                user_data.append({
                    'Username': username,
                    'Nama': details['nama'],
                    'Email': details['email'],
                    'Phone': details['phone']
                })
            
            df_users = pd.DataFrame(user_data)
            st.dataframe(df_users, use_container_width=True, hide_index=True)
            
            st.markdown("---")
            st.markdown("#### Hapus User")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                username_to_delete = st.selectbox(
                    "Pilih user untuk dihapus",
                    options=[u for u in users_db.keys() if u != 'admin'],
                    key="delete_username"
                )
            
            with col2:
                st.markdown("")
                if st.button(" Hapus", use_container_width=True, type="secondary"):
                    success, message = delete_user(username_to_delete)
                    if success:
                        st.success(f" {message}")
                        st.rerun()
                    else:
                        st.error(f" {message}")


def show_about_page():
    """Display about page."""
    st.markdown("<h1 style='color: #1f77b4;'> About This App</h1>", unsafe_allow_html=True)
    st.markdown("---")
    
    st.markdown("""
    ##  Laporan Keuangan Personal
    
    **Sistem Manajemen Keuangan Pribadi dengan Analisis Net Worth dan Cash Flow**
    
    Aplikasi ini dirancang untuk membantu Anda mengelola dan menganalisis kondisi finansial pribadi secara menyeluruh.
    
    ###  Tujuan Aplikasi
    Aplikasi ini bertujuan untuk:
    - Memberikan wawasan mendalam tentang posisi finansial Anda
    - Membantu Anda membuat keputusan keuangan yang lebih baik
    - Melacak aset dan liabilitas dengan mudah
    - Mengidentifikasi area yang perlu perbaikan
    
    ###  Fitur Utama
    
    ####  Tracking Aset & Liabilitas
    - Catat semua aset Anda: Kas, Deposito, Saham, Crypto, Kendaraan, dll
    - Catat semua liabilitas: Kredit, Kartu Kredit, Pinjaman Pribadi, dll
    - Data tersimpan otomatis dan aman
    
    ####  Perhitungan Net Worth
    - Perhitungan otomatis total aset dan liabilitas
    - Kalkulasi net worth real-time
    - Tracking perubahan net worth seiring waktu
    
    ####  Analisis Cash Flow
    - Analisis arus kas bulanan
    - Identifikasi surplus atau defisit
    - Visualisasi pola pengeluaran
    
    ####  Visualisasi Profesional
    - Grafik distribusi aset dalam bentuk pie chart
    - Grafik perbandingan aset vs liabilitas
    - Dashboard yang mudah dipahami
    
    ####  Rekomendasi Finansial
    - Saran otomatis berdasarkan kondisi finansial Anda
    - Identifikasi risiko finansial
    - Rekomendasi untuk perbaikan
    
    ####  Keamanan Data
    - Autentikasi login yang aman
    - Data terenkripsi dan tersimpan private
    - Setiap user memiliki data sendiri
    - Backup otomatis dalam format JSON
    
    ###  Fitur Admin
    - Kelola user: Add, Edit, Delete
    - Lihat semua data user
    - Pantau aktivitas pengguna
    
    ###  Teknologi
    - Built with **Streamlit** - Web framework Python modern
    - **Plotly** untuk visualisasi interaktif
    - **Pandas** untuk data processing
    - **JSON** untuk penyimpanan data
    
    ---
    
    ###  Informasi Tambahan
    
    **Versi:** v1.0 - February 2026
    
    **Fitur Multi-User:**
    - Login system dengan autentikasi
    - User management yang powerful
    - Personal data isolation untuk privasi
    
    **Penyimpanan Data:**
    - JSON-based persistence
    - Auto-save pada setiap operasi
    - Data recovery otomatis
    
    **Cocok Digunakan Oleh:**
    - Individu yang ingin memahami kondisi keuangan mereka
    - Keluarga yang ingin merencanakan keuangan bersama
    - Mahasiswa yang belajar personal finance
    - Professional yang perlu tracking aset
    
    **Support:** Untuk pertanyaan atau bantuan, silakan hubungi administrator.
    """)


def show_tutorial_page():
    """Display tutorial/cara menggunakan page."""
    st.markdown("<h1 style='color: #1f77b4;'> Cara Menggunakan Aplikasi</h1>", unsafe_allow_html=True)
    st.markdown("---")
    
    st.markdown("""
    ##  Panduan Lengkap Penggunaan
    
    ### 1 Login ke Aplikasi
    
    **Langkah:**
    - Masukkan username Anda di form login
    - Masukkan password Anda
    - Klik tombol " Login"
    - Tunggu hingga redirect ke dashboard
    
    **Demo Credentials:**
    ```
     Admin: admin / admin123
     User: user / password123
     Test: test / test123
    ```
    
    ---
    
    ### 2 Menginput Data Aset
    
    **Apa itu Aset?**
    Aset adalah semua hal berharga yang Anda miliki, termasuk:
    
    | Kategori | Contoh |
    |----------|--------|
    |  Kas & Tabungan | Uang di rekening, tabungan, emergency fund |
    |  Deposito | Deposito berjangka, saving bonds |
    |  Saham | Saham, reksadana, ETF |
    |  Crypto | Bitcoin, Ethereum, cryptocurrency lainnya |
    |  Kendaraan | Mobil, motor, sepeda |
    |  Lainnya | Rumah, tanah, perhiasan, barang berharga |
    
    **Cara Input:**
    1. Lihat section " Aset Anda" di dashboard
    2. Klik "Ekspansi" untuk membuka form input
    3. Masukkan nilai untuk setiap kategori aset
    4. Nilai akan otomatis tersimpan
    
    **Tips:**
    - Masukkan estimasi jujur untuk setiap aset
    - Update nilai jika ada perubahan signifikan
    - Nilai dalam Rupiah (Rp)
    
    ---
    
    ### 3 Menginput Data Liabilitas (Hutang)
    
    **Apa itu Liabilitas?**
    Liabilitas adalah semua hutang/kewajiban finansial Anda:
    
    | Kategori | Contoh |
    |----------|--------|
    |  Kredit Kendaraan | KPR mobil, kredit motor |
    |  Kartu Kredit | Saldo hutang kartu kredit |
    |  Pinjaman Pribadi | Kredit tanpa agunan, pinjaman online |
    |  Utang Lainnya | Cicilan medical, education loan |
    
    **Cara Input:**
    1. Lihat section " Liabilitas Anda" di dashboard
    2. Klik "Ekspansi" untuk membuka form input
    3. Masukkan saldo hutang untuk setiap kategori
    4. Nilai akan otomatis tersimpan
    
    **Tips:**
    - Masukkan sisa saldo, bukan cicilan bulanan
    - Update secara berkala seiring pembayaran
    - Hitung dengan akurat untuk analisis yang tepat
    
    ---
    
    ### 4 Generate Laporan Keuangan
    
    **Langkah:**
    1. Setelah input aset dan liabilitas
    2. Klik tombol " Generate Laporan Keuangan"
    3. Tunggu proses loading
    4. Lihat hasil laporan yang ditampilkan
    
    **Hasil Laporan Mencakup:**
    - **KPI Cards**: Total Aset, Total Liabilitas, Net Worth, Cash Flow
    - **Analisis Kesehatan**: Status kesehatan finansial Anda
    - **Visualisasi Grafis**: Pie chart, bar chart, komparasi
    - **Tabel Detail**: Semua metrik keuangan dalam tabel
    
    ---
    
    ### 5 Memahami Hasil Laporan
    
    ** Ringkasan Keuangan (KPI Cards)**
    - **Total Aset**: Jumlah semua aset yang Anda miliki
    - **Total Liabilitas**: Jumlah semua utang Anda
    - **Net Worth**: Aset - Liabilitas (kekayaan bersih Anda)
    - **Cash Flow**: Pendapatan - Pengeluaran (jika ada input)
    
    ** Analisis Kesehatan Finansial**
    
    Status Kesehatan:
    -  **SEHAT**: Kondisi finansial baik
    -  **PERLU PERHATIAN**: Ada area yang perlu diperbaiki
    -  **RISIKO TINGGI**: Situasi finansial kritis
    
    Metrik yang Dievaluasi:
    - **Net Worth Sign**: Positif atau negatif
    - **Debt to Asset Ratio**: Persentase hutang terhadap aset
    - **Cash Flow**: Apakah surplus atau defisit
    - **Savings Ratio**: Persentase tabungan
    - **Debt to Income**: Persentase hutang terhadap pendapatan
    
    ** Rekomendasi Finansial**
    - Saran spesifik berdasarkan kondisi Anda
    - Langkah konkret untuk perbaikan
    - Prioritas aksi yang perlu dilakukan
    
    ---
    
    ### 6 Fitur Admin (Hanya untuk Admin)
    
    **Akses Admin Panel:**
    1. Login sebagai admin
    2. Klik tombol " Admin Panel" di sidebar
    3. Anda akan masuk ke Admin Panel
    
    **Di Admin Panel Anda Bisa:**
    
    **Tab: Tambah User**
    - Masukkan username baru
    - Buat password yang kuat
    - Input nama lengkap
    - Masukkan email
    - Input nomor telepon
    - Klik " Tambah User"
    
    **Tab: Daftar User**
    - Lihat semua user terdaftar
    - Kolom: Username, Nama, Email, No Telepon
    - Hapus user jika diperlukan
    - (Admin tidak bisa dihapus)
    
    **Validasi Saat Tambah User:**
    - Username harus unik (tidak boleh duplikat)
    - Password minimal 6 karakter
    - Email harus format valid (ada @)
    - No telepon minimal 10 digit
    
    ---
    
    ### 7 Menyimpan & Memulihkan Data
    
    **Penyimpanan Otomatis:**
    - Data tersimpan otomatis saat Generate Laporan
    - Semua data disimpan dalam format JSON
    - File tersimpan di folder `data/`
    
    **File Penyimpanan:**
    - `users.json` - Data user (credentials, profil)
    - `<username>.json` - Data aset/liabilitas, periode, dan histori analisis per user (non-admin)
    
    **Memulihkan Data:**
    - Saat login, data lama akan otomatis dimuat
    - Anda akan melihat notifikasi " Data dimuat dari penyimpanan"
    - Tidak perlu input ulang data sebelumnya
    
    ---
    
    ### 8 Tips & Trik
    
    ** Best Practices**
    1. Update data secara rutin (minimal sebulan sekali)
    2. Masukkan data yang akurat untuk analisis yang tepat
    3. Gunakan kategori sesuai dengan jenis aset/liabilitas
    4. Simpan laporan untuk referensi nanti
    
    ** Hal yang Perlu Diperhatian**
    1. Password harus kuat dan unik
    2. Jangan bagikan username/password
    3. Data admin jangan dihapus
    4. Backup data secara berkala
    
    ** Keamanan**
    1. Password di-hash dengan SHA256
    2. Data isolated per user
    3. Session berbasis browser
    4. Logout saat selesai untuk keamanan
    
    ---
    
    ### 9 FAQ & Troubleshooting
    
    **Q: Lupa password saya?**
    A: Hubungi admin untuk reset password
    
    **Q: Data saya tidak muncul setelah logout?**
    A: Data seharusnya otomatis dimuat saat login. Jika tidak, cek file `data/<username>.json`
    
    **Q: Username sudah ada tapi saya tidak ingat ada siapa?**
    A: Lihat di Admin Panel  Daftar User untuk melihat semua user
    
    **Q: Bagaimana menghapus akun?**
    A: Admin dapat menghapus user di Admin Panel  Daftar User (kecuali admin sendiri)
    
    **Q: File JSON rusak?**
    A: Hubungi admin untuk restore dari backup atau reset
    
    **Q: Bagaimana cara export data saya?**
    A: Saat ini belum ada fitur export, data tersimpan dalam JSON di folder data/
    
    ---
    
    ###  Logout & Closing
    
    **Cara Logout:**
    1. Lihat sidebar di sebelah kiri
    2. Scroll ke bawah
    3. Klik tombol " Logout"
    4. Anda akan kembali ke halaman login
    5. Semua data tersimpan dan siap dimuat lagi
    
    **Terima Kasih telah menggunakan Laporan Keuangan Personal!**
    
    Semoga aplikasi ini membantu Anda mengelola keuangan pribadi dengan lebih baik. 
    """)


def show_history_page():
    """Display analysis history page for current user."""
    st.markdown("### Riwayat Analisis")
    st.markdown("---")

    if st.session_state.username == 'admin':
        st.info("Riwayat analisis tidak tersedia untuk akun admin.")
        return

    history = load_financial_analysis_history(st.session_state.username)
    if not history:
        st.info("Belum ada riwayat analisis yang tersimpan.")
        st.caption("Klik tombol 'Simpan Analisis' setelah generate laporan untuk menambahkan riwayat.")
        return

    st.success(f"Ditemukan {len(history)} riwayat analisis untuk akun @{st.session_state.username}.")

    reversed_history = list(reversed(list(enumerate(history))))
    for idx, (original_index, item) in enumerate(reversed_history, 1):
        analysis = item.get('analysis', {})
        saved_at = item.get('saved_at', '-')
        health = analysis.get('overall_health', '-')
        generated_at = analysis.get('generated_at', '-')
        period_month = analysis.get('period_month', '-')
        period_year = analysis.get('period_year', '-')

        title = f"Riwayat #{idx} | Periode: {period_month} {period_year} | Status: {health} | Disimpan: {saved_at}"
        with st.expander(title):
            delete_col1, delete_col2 = st.columns([4, 1])
            with delete_col2:
                if st.button(" Hapus Log", key=f"delete_history_{original_index}", use_container_width=True):
                    ok, msg = delete_financial_analysis_by_index(st.session_state.username, original_index)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

            st.markdown(f"**Periode Data:** {period_month} {period_year}")
            st.markdown(f"**Waktu Generate:** {generated_at}")
            st.markdown(f"**Waktu Simpan:** {saved_at}")

            metrics = analysis.get('metrics', {})
            if metrics:
                st.markdown("#### Ringkasan Keuangan")
                col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
                with col_kpi1:
                    st.metric("Total Aset", format_currency(metrics.get('total_assets', 0)))
                with col_kpi2:
                    st.metric("Total Liabilitas", format_currency(metrics.get('total_liabilities', 0)))
                with col_kpi3:
                    st.metric("Net Worth", format_currency(metrics.get('net_worth', 0)))
                with col_kpi4:
                    st.metric("Cash Flow", format_currency(metrics.get('cash_flow', 0)))

                col_r1, col_r2, col_r3 = st.columns(3)
                with col_r1:
                    st.metric("Savings Ratio", f"{metrics.get('savings_ratio', 0):.2f}%")
                with col_r2:
                    st.metric("Debt to Asset", f"{metrics.get('debt_to_asset', 0):.2f}%")
                with col_r3:
                    st.metric("Debt to Income", f"{metrics.get('debt_to_income', 0):.2f}%")

            analysis_text = analysis.get('analysis_text')
            if analysis_text:
                st.markdown("**Ringkasan Analisis:**")
                st.write(analysis_text)

            recommendations_text = analysis.get('recommendations_text')
            if recommendations_text:
                st.markdown("**Rekomendasi:**")
                st.write(recommendations_text)

            expert_result = analysis.get('expert_result', {})
            ml_prediction = analysis.get('ml_prediction', {})
            hybrid_decision = analysis.get('hybrid_decision', {})

            if expert_result or ml_prediction or hybrid_decision:
                st.markdown("#### Hybrid AI Snapshot")
                if expert_result:
                    st.markdown(f"**Status Sistem Pakar:** {expert_result.get('status', '-')}")
                if ml_prediction:
                    st.markdown(
                        f"**Prediksi ML:** {ml_prediction.get('prediction', '-')} "
                        f"({ml_prediction.get('confidence', 0.0):.2%})"
                    )
                    confidence_scores = ml_prediction.get('confidence_scores', {})
                    if confidence_scores:
                        conf_df = pd.DataFrame(
                            {
                                'Class': list(confidence_scores.keys()),
                                'Confidence': [round(v, 4) for v in confidence_scores.values()]
                            }
                        )
                        st.dataframe(conf_df, use_container_width=True, hide_index=True)
                if hybrid_decision:
                    st.markdown(f"**Final Hybrid Decision:** {hybrid_decision.get('final_status', '-')}")
                    st.markdown(f"**Confidence Level:** {hybrid_decision.get('confidence_level', '-')}")
                    st.markdown(f"**Alasan:** {hybrid_decision.get('reason', '-')}")

            model_evaluation = analysis.get('model_evaluation', {})
            if model_evaluation:
                st.markdown("#### Model Evaluation (Academic)")
                col_m1, col_m2, col_m3, col_m4 = st.columns(4)
                with col_m1:
                    st.metric("Accuracy Train", f"{model_evaluation.get('accuracy_train', 0):.2%}")
                with col_m2:
                    st.metric("Accuracy Test", f"{model_evaluation.get('accuracy_test', 0):.2%}")
                with col_m3:
                    st.metric("F1 Macro", f"{model_evaluation.get('f1_macro', 0):.4f}")
                with col_m4:
                    st.metric("AUC Macro", f"{model_evaluation.get('roc_auc_macro', 0):.4f}")

                col_m5, col_m6, col_m7, col_m8 = st.columns(4)
                with col_m5:
                    st.metric("Precision Macro", f"{model_evaluation.get('precision_macro', 0):.4f}")
                with col_m6:
                    st.metric("Recall Macro", f"{model_evaluation.get('recall_macro', 0):.4f}")
                with col_m7:
                    st.metric("CV Mean Accuracy", f"{model_evaluation.get('cv_mean_accuracy', 0):.4f}")
                with col_m8:
                    st.metric("CV Std Dev", f"{model_evaluation.get('cv_std_accuracy', 0):.4f}")

                overfitting_warning = model_evaluation.get('overfitting_warning', False)
                overfitting_gap = model_evaluation.get('overfitting_gap', 0.0)
                if overfitting_warning:
                    st.warning(f"Model berpotensi overfitting (gap train-test: {overfitting_gap:.2%})")
                else:
                    st.success(f"Tidak ada overfitting signifikan (gap train-test: {overfitting_gap:.2%})")

                # Render charts from saved JSON-compatible data
                class_names = model_evaluation.get('class_names', [])
                confusion_matrix_data = model_evaluation.get('confusion_matrix', [])
                if class_names and confusion_matrix_data:
                    history_cm_fig = go.Figure(
                        data=go.Heatmap(
                            z=confusion_matrix_data,
                            x=class_names,
                            y=class_names,
                            colorscale='Blues',
                            showscale=True,
                            text=confusion_matrix_data,
                            texttemplate="%{text}"
                        )
                    )
                    history_cm_fig.update_layout(
                        title="Confusion Matrix (Saved)",
                        xaxis_title="Predicted Label",
                        yaxis_title="True Label"
                    )
                    st.plotly_chart(
                        history_cm_fig,
                        use_container_width=True,
                        key=f"history_cm_chart_{original_index}"
                    )

                roc_curves = model_evaluation.get('roc_curves', {})
                if roc_curves:
                    history_roc_fig = go.Figure()
                    for class_name, roc_data in roc_curves.items():
                        history_roc_fig.add_trace(
                            go.Scatter(
                                x=roc_data.get('fpr', []),
                                y=roc_data.get('tpr', []),
                                mode='lines',
                                name=f"{class_name} (AUC={roc_data.get('auc', 0):.3f})"
                            )
                        )
                    history_roc_fig.add_trace(
                        go.Scatter(
                            x=[0, 1],
                            y=[0, 1],
                            mode='lines',
                            name='Random Baseline',
                            line={'dash': 'dash', 'color': 'gray'}
                        )
                    )
                    history_roc_fig.update_layout(
                        title='ROC Curve (Saved)',
                        xaxis_title='False Positive Rate',
                        yaxis_title='True Positive Rate'
                    )
                    st.plotly_chart(
                        history_roc_fig,
                        use_container_width=True,
                        key=f"history_roc_chart_{original_index}"
                    )

                auc_per_class = model_evaluation.get('roc_auc_per_class', {})
                if auc_per_class:
                    auc_df = pd.DataFrame(
                        {
                            'Class': list(auc_per_class.keys()),
                            'AUC': [round(v, 4) for v in auc_per_class.values()]
                        }
                    )
                    st.markdown("**AUC per Kelas (Saved)**")
                    st.dataframe(auc_df, use_container_width=True, hide_index=True)


def format_currency(value):
    """Format value as Indonesian Rupiah currency."""
    return f"Rp {value:,.0f}"


def main():
    """Main application function."""
    
    # Initialize page state flags
    if 'show_about' not in st.session_state:
        st.session_state.show_about = False
    if 'show_tutorial' not in st.session_state:
        st.session_state.show_tutorial = False
    if 'show_history' not in st.session_state:
        st.session_state.show_history = False
    if 'latest_analysis_record' not in st.session_state:
        st.session_state.latest_analysis_record = None
    
    # Sidebar information dan logout
    with st.sidebar:
        # Title di sidebar
        st.markdown(
            '<h2 style="text-align: center; color: #1f77b4; margin-bottom: 10px;"> Laporan Keuangan Personal</h2>',
            unsafe_allow_html=True
        )
        st.markdown(
            '<p style="text-align: center; color: #666; font-size: 0.9em; margin-bottom: 15px;">Sistem Manajemen Keuangan Pribadi</p>',
            unsafe_allow_html=True
        )
        st.markdown("---")
        
        # User info
        users_db = load_users_db()
        user_info = users_db.get(st.session_state.username, {})
        user_nama = user_info.get('nama', st.session_state.username)
        user_email = user_info.get('email', '-')
        
        st.markdown(f"###  {user_nama}")
        st.markdown(f"*@{st.session_state.username}*")
        st.markdown(f" {user_email}")
        st.markdown("---")
        
        
        
        # Dashboard button
        if st.button(" Dashboard", use_container_width=True, type="primary"):
            st.session_state.show_about = False
            st.session_state.show_tutorial = False
            st.session_state.show_history = False
            st.session_state.show_admin = False
            st.rerun()
        
        st.markdown("---")
        
        # Admin panel access
        if st.session_state.username == 'admin':
            if st.button(" Admin Panel", use_container_width=True, type="secondary"):
                st.session_state.show_admin = not st.session_state.get('show_admin', False)
                st.session_state.show_about = False
                st.session_state.show_tutorial = False
                st.session_state.show_history = False
                st.rerun()
        
        st.markdown("")

        st.markdown("---")

        # Navigation buttons
        if st.button(" About", use_container_width=True, type="secondary"):
            st.session_state.show_about = True
            st.session_state.show_tutorial = False
            st.session_state.show_history = False
            st.session_state.show_admin = False
            st.rerun()
        
        if st.button(" Tutorial", use_container_width=True, type="secondary"):
            st.session_state.show_tutorial = True
            st.session_state.show_about = False
            st.session_state.show_history = False
            st.session_state.show_admin = False
            st.rerun()
        
        if st.session_state.username != 'admin':
            if st.button("History", use_container_width=True, type="secondary"):
                st.session_state.show_history = True
                st.session_state.show_about = False
                st.session_state.show_tutorial = False
                st.session_state.show_admin = False
                st.rerun()

        st.markdown("---")
        
        # Logout button
        if st.button(" Logout", use_container_width=True):
            # remove persistent token if present
            try:
                params = st.experimental_get_query_params()
                auth_token = params.get('auth', [None])[0]
                if auth_token:
                    remove_session_token(auth_token)
                    st.experimental_set_query_params()
            except Exception:
                pass

            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.show_admin = False
            st.session_state.show_about = False
            st.session_state.show_tutorial = False
            st.session_state.show_history = False
            st.success(" Anda telah logout")
            st.rerun()

    
    # Route to appropriate page based on session state
    if st.session_state.get('show_about', False):
        show_about_page()
    elif st.session_state.get('show_tutorial', False):
        show_tutorial_page()
    elif st.session_state.get('show_history', False):
        show_history_page()
    elif st.session_state.get('show_admin', False) and st.session_state.username == 'admin':
        show_admin_panel()
    else:
        # Main Content: Personal Financial Report Dashboard
        st.write("Kelola data aset dan liabilitas Anda, lihat net worth dan analisa kesehatan finansial secara menyeluruh.")
        
        st.markdown("---")
        
        # Initialize financial data
        financial_data = initialize_financial_data()
        
        # Try load data dari JSON untuk user ini
        saved_data = load_financial_data_from_json(st.session_state.username)
        if saved_data:
            assets = saved_data.get('assets', financial_data['assets'])
            liabilities = saved_data.get('liabilities', financial_data['liabilities'])
        else:
            assets = financial_data['assets']
            liabilities = financial_data['liabilities']

        # Periode data aset/liabilitas
        now = datetime.now()
        default_month = saved_data.get('period_month', MONTH_OPTIONS[now.month - 1]) if saved_data else MONTH_OPTIONS[now.month - 1]
        default_year = int(saved_data.get('period_year', now.year)) if saved_data else now.year

        if 'input_period_month' not in st.session_state:
            st.session_state.input_period_month = default_month
        if 'input_period_year' not in st.session_state:
            st.session_state.input_period_year = default_year

        st.subheader(" Periode Data")
        period_col1, period_col2 = st.columns(2)
        with period_col1:
            period_month = st.selectbox(
                "Bulan Data Aset/Liabilitas",
                options=MONTH_OPTIONS,
                key="input_period_month"
            )
        with period_col2:
            period_year = st.number_input(
                "Tahun Data Aset/Liabilitas",
                min_value=2000,
                max_value=2100,
                step=1,
                key="input_period_year"
            )

        # Display input sections
        assets = display_asset_input_section(assets)
        liabilities = display_liability_input_section(liabilities)

        # Ask for monthly income & expense (required for ML + expert system)
        st.subheader(" Pendapatan & Pengeluaran Bulanan")
        col_a, col_b = st.columns(2)
        with col_a:
            monthly_income = st.number_input(
                "Pendapatan Bulanan (Rp)", min_value=0, value=st.session_state.financial_report['income_expense'].get('monthly_income', 0), step=100000, key='input_monthly_income'
            )
        with col_b:
            monthly_expense = st.number_input(
                "Pengeluaran Bulanan (Rp)", min_value=0, value=st.session_state.financial_report['income_expense'].get('monthly_expense', 0), step=100000, key='input_monthly_expense'
            )
        
        # Button untuk generate report
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            generate_btn = st.button(
                " Generate Laporan Keuangan",
                use_container_width=True,
                type="primary",
                key="generate_report_btn"
            )
        
        if generate_btn:
            st.markdown("---")
            # Update session state dengan latest data
            st.session_state.financial_report['assets'] = assets
            st.session_state.financial_report['liabilities'] = liabilities
            # Save income/expense to session state
            st.session_state.financial_report['income_expense']['monthly_income'] = monthly_income
            st.session_state.financial_report['income_expense']['monthly_expense'] = monthly_expense
            
            # Save financial data to JSON
            save_financial_data_to_json(st.session_state.username, {
                'assets': assets,
                'liabilities': liabilities,
                'period_month': period_month,
                'period_year': int(period_year)
            })
            
            # Validate income before proceeding with Hybrid AI
            if monthly_income <= 0:
                st.session_state.latest_analysis_record = None
                st.error(" Pendapatan bulanan harus > 0 untuk menjalankan analisis Hybrid AI")
            else:
                # Generate dan display report using provided income/expense
                analysis_result = generate_financial_report(
                    assets,
                    liabilities,
                    monthly_income=monthly_income,
                    monthly_expense=monthly_expense,
                    format_currency_func=format_currency,
                    period_month=period_month,
                    period_year=int(period_year)
                )
                # Keep latest generated analysis so it can be saved on a later rerun
                st.session_state.latest_analysis_record = {
                    'overall_health': analysis_result.get('overall_health'),
                    'metrics': analysis_result.get('metrics'),
                    'analysis_text': analysis_result.get('analysis_text'),
                    'recommendations_text': analysis_result.get('recommendations_text'),
                    'generated_at': analysis_result.get('generated_at'),
                    'period_month': period_month,
                    'period_year': int(period_year)
                }

                # --- Hybrid AI Integration ---
                st.markdown("---")
                st.markdown("##  Hybrid AI Analysis")

                # Prepare features for Hybrid pipeline
                metrics = analysis_result.get('metrics', {})
                savings = metrics.get('total_assets', 0)
                debt = metrics.get('total_liabilities', 0)

                # 1) Expert System
                expert_result = diagnose_financial_health(monthly_income, monthly_expense, savings, debt)
                st.subheader(" Expert System")
                st.markdown(f"**Status (Sistem Pakar):** {expert_result['status']}")
                st.markdown(expert_result['explanation'])

                # 2) Machine Learning - train and evaluate from real dataset
                ml_info = None
                with st.spinner('Melatih dan mengevaluasi model ML dari financial_training_data.csv...'):
                    try:
                        ml_info = train_financial_model(data_path='data/financial_training_data.csv')
                        st.success(
                            f"Model selesai dilatih | Accuracy train: {ml_info.get('accuracy_train', 0):.2%} "
                            f"| Accuracy test: {ml_info.get('accuracy_test', 0):.2%}"
                        )
                    except Exception as e:
                        st.error(f"Gagal melatih model: {e}")

                # Make ML prediction (always call train_financial_model() before prediction if you prefer retraining)
                try:
                    ml_pred = predict_financial_status(monthly_income, monthly_expense, savings, debt)
                except FileNotFoundError:
                    # As a fallback, train then predict
                    ml_info = train_financial_model(data_path='data/financial_training_data.csv')
                    ml_pred = predict_financial_status(monthly_income, monthly_expense, savings, debt)

                st.subheader(" Machine Learning Prediction")
                st.markdown(f"**Prediksi (ML):** {ml_pred.get('prediction')}  **Confidence:** {ml_pred.get('confidence'):.2%}")

                # Confidence per class
                st.markdown("**Confidence per class:**")
                for cls, score in ml_pred.get('confidence_scores', {}).items():
                    st.write(f"- {cls}: {score:.2%}")

                # Feature importance
                try:
                    ml_model_obj = FinancialMLModel()
                    feature_importance = ml_model_obj.get_feature_importance()
                except Exception:
                    feature_importance = {}

                if feature_importance:
                    st.markdown("**Feature Importance**")
                    fi_items = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
                    fi_names = [k for k, _ in fi_items]
                    fi_scores = [v for _, v in fi_items]
                    fig = {
                        'data': [{
                            'type': 'bar',
                            'x': fi_scores,
                            'y': fi_names,
                            'orientation': 'h'
                        }],
                        'layout': {'title': 'Feature Importance'}
                    }
                    st.plotly_chart(fig, use_container_width=True)

                # Show academic model evaluation
                if ml_info:
                    st.markdown("---")
                    st.markdown("## Model Evaluation (Academic)")

                    col_m1, col_m2, col_m3 = st.columns(3)
                    with col_m1:
                        st.metric("Accuracy Train", f"{ml_info.get('accuracy_train', 0):.2%}")
                    with col_m2:
                        st.metric("Accuracy Test", f"{ml_info.get('accuracy_test', 0):.2%}")
                    with col_m3:
                        st.metric("F1 Macro", f"{ml_info.get('f1_macro', 0):.4f}")

                    col_m4, col_m5, col_m6 = st.columns(3)
                    with col_m4:
                        st.metric("Precision Macro", f"{ml_info.get('precision_macro', 0):.4f}")
                    with col_m5:
                        st.metric("Recall Macro", f"{ml_info.get('recall_macro', 0):.4f}")
                    with col_m6:
                        st.metric("AUC Macro", f"{ml_info.get('roc_auc_macro', 0):.4f}")

                    col_cv1, col_cv2 = st.columns(2)
                    with col_cv1:
                        st.metric("CV Mean Accuracy", f"{ml_info.get('cv_mean_accuracy', 0):.4f}")
                    with col_cv2:
                        st.metric("CV Std Dev", f"{ml_info.get('cv_std_accuracy', 0):.4f}")

                    class_names = ml_info.get('class_names', [])
                    cm = ml_info.get('confusion_matrix', [])
                    if cm and class_names:
                        cm_fig = go.Figure(
                            data=go.Heatmap(
                                z=cm,
                                x=class_names,
                                y=class_names,
                                colorscale='Blues',
                                showscale=True,
                                text=cm,
                                texttemplate="%{text}"
                            )
                        )
                        cm_fig.update_layout(
                            title="Confusion Matrix",
                            xaxis_title="Predicted Label",
                            yaxis_title="True Label"
                        )
                        st.plotly_chart(cm_fig, use_container_width=True)

                    roc_curves = ml_info.get('roc_curves', {})
                    if roc_curves:
                        roc_fig = go.Figure()
                        for class_name, roc_data in roc_curves.items():
                            roc_fig.add_trace(
                                go.Scatter(
                                    x=roc_data.get('fpr', []),
                                    y=roc_data.get('tpr', []),
                                    mode='lines',
                                    name=f"{class_name} (AUC={roc_data.get('auc', 0):.3f})"
                                )
                            )
                        roc_fig.add_trace(
                            go.Scatter(
                                x=[0, 1],
                                y=[0, 1],
                                mode='lines',
                                name='Random Baseline',
                                line={'dash': 'dash', 'color': 'gray'}
                            )
                        )
                        roc_fig.update_layout(
                            title='ROC Curve (One-vs-Rest)',
                            xaxis_title='False Positive Rate',
                            yaxis_title='True Positive Rate'
                        )
                        st.plotly_chart(roc_fig, use_container_width=True)

                        auc_per_class = ml_info.get('roc_auc_per_class', {})
                        if auc_per_class:
                            auc_df = pd.DataFrame(
                                {
                                    'Class': list(auc_per_class.keys()),
                                    'AUC': [round(v, 4) for v in auc_per_class.values()]
                                }
                            )
                            st.markdown("**AUC per Kelas**")
                            st.dataframe(auc_df, use_container_width=True)

                    overfitting_gap = ml_info.get('overfitting_gap', 0.0)
                    if ml_info.get('overfitting_warning', False):
                        st.warning(
                            f"Model berpotensi overfitting (gap train-test: {overfitting_gap:.2%})"
                        )
                    else:
                        st.success(
                            f"Tidak ada indikasi overfitting signifikan (gap train-test: {overfitting_gap:.2%})"
                        )

                # Hybrid comparison
                st.markdown("---")
                st.subheader(" Perbandingan Hasil (Hybrid)")
                expert_status = expert_result.get('status')
                ml_status = ml_pred.get('prediction')
                st.markdown(f"- Sistem Pakar: **{expert_status}**")
                st.markdown(f"- ML Prediction: **{ml_status}**")

                hybrid_decision = get_hybrid_decision(
                    expert_status=expert_status,
                    ml_status=ml_status,
                    ml_confidence=ml_pred.get('confidence', 0.0)
                )

                st.markdown(f"**Final Hybrid Decision:** {hybrid_decision.get('final_status')}")
                st.markdown(f"**Confidence Level:** {hybrid_decision.get('confidence_level')}")
                st.markdown(f"**Alasan:** {hybrid_decision.get('reason')}")

                # Enrich saved snapshot so History mirrors dashboard analysis content
                model_evaluation_snapshot = {}
                if ml_info:
                    model_evaluation_snapshot = {
                        'accuracy_train': ml_info.get('accuracy_train', 0.0),
                        'accuracy_test': ml_info.get('accuracy_test', 0.0),
                        'precision_macro': ml_info.get('precision_macro', 0.0),
                        'recall_macro': ml_info.get('recall_macro', 0.0),
                        'f1_macro': ml_info.get('f1_macro', 0.0),
                        'roc_auc_macro': ml_info.get('roc_auc_macro', 0.0),
                        'cv_mean_accuracy': ml_info.get('cv_mean_accuracy', 0.0),
                        'cv_std_accuracy': ml_info.get('cv_std_accuracy', 0.0),
                        'overfitting_warning': ml_info.get('overfitting_warning', False),
                        'overfitting_gap': ml_info.get('overfitting_gap', 0.0),
                        'class_names': ml_info.get('class_names', []),
                        'confusion_matrix': ml_info.get('confusion_matrix', []),
                        'roc_curves': ml_info.get('roc_curves', {}),
                        'roc_auc_per_class': ml_info.get('roc_auc_per_class', {}),
                        'feature_importance': feature_importance
                    }

                st.session_state.latest_analysis_record.update(
                    {
                        'expert_result': {
                            'status': expert_result.get('status'),
                            'explanation': expert_result.get('explanation')
                        },
                        'ml_prediction': {
                            'prediction': ml_pred.get('prediction'),
                            'confidence': ml_pred.get('confidence', 0.0),
                            'confidence_scores': ml_pred.get('confidence_scores', {})
                        },
                        'hybrid_decision': hybrid_decision,
                        'model_evaluation': model_evaluation_snapshot
                    }
                )

                # Academic explanation
                st.markdown("---")
                st.markdown("**Penjelasan Akademik Singkat:** Sistem ini menggabungkan aturan ahli (rule-based) untuk interpretabilitas dan model Random Forest untuk generalisasi data; ketika keduanya berbeda, pengguna diberi peringatan untuk tinjauan lebih lanjut.")

        # Allow non-admin users to save latest generated analysis
        if st.session_state.username != 'admin':
            if st.session_state.get('latest_analysis_record'):
                if st.button(" Simpan Analisis", use_container_width=True, key="save_analysis_btn"):
                    ok = save_financial_analysis_to_json(
                        st.session_state.username,
                        st.session_state.latest_analysis_record
                    )
                    if ok:
                        st.success(" Hasil analisis berhasil disimpan")
                    else:
                        st.error(" Gagal menyimpan hasil analisis")
        
        # Footer (outside tabs)
        st.markdown("---")
        st.markdown("""
        <div style='text-align: center; color: #666; margin-top: 30px;'>
            <small>
                 AI Financial Decision Support System | Untuk Keperluan Akademik<br>
                Powered by Streamlit, Scikit-learn & Python
            </small>
        </div>
        """, unsafe_allow_html=True)


if __name__ == '__main__':
    # Initialize session state for login
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'show_admin' not in st.session_state:
        st.session_state.show_admin = False
    if 'show_about' not in st.session_state:
        st.session_state.show_about = False
    if 'show_tutorial' not in st.session_state:
        st.session_state.show_tutorial = False
    if 'show_history' not in st.session_state:
        st.session_state.show_history = False
    if 'last_activity_time' not in st.session_state:
        st.session_state.last_activity_time = time.time()
    if 'session_timeout_message' not in st.session_state:
        st.session_state.session_timeout_message = False
    
    # If an auth token exists in the URL, validate it and restore session
    try:
        params = st.experimental_get_query_params()
        auth_token = params.get('auth', [None])[0]
        if auth_token and not st.session_state.get('logged_in', False):
            username_from_token = validate_session_token(auth_token)
            if username_from_token:
                st.session_state.logged_in = True
                st.session_state.username = username_from_token
                st.session_state.last_activity_time = time.time()
    except Exception:
        auth_token = None

    # Check for session timeout before doing anything
    check_session_timeout()
    
    # Load users database
    load_users_db()
    
    # Check login status
    if st.session_state.logged_in:
        main()
    else:
        show_login_page()


