import streamlit as st
import os
import re
import smtplib
from email.message import EmailMessage
from dataclasses import dataclass
import pandas as pd
import time 

# --- Konfigurasi File Database ---
FILE_PATH = "database.txt"

# --- Bagian 1: Penanganan Error & Custom Exception ---

class DataManagerError(Exception):
    """Exception khusus untuk operasi manajemen data."""
    pass

# --- Bagian 2: Konsep OOP, Class & Enkapsulasi ---

@dataclass
class Mahasiswa:
    """Class dasar untuk merepresentasikan data Mahasiswa."""
    _nim: str
    _nama: str
    _jurusan: str
    _semester: int     # <--- Atribut Semester

    # Getter methods
    def get_nim(self):
        return self._nim
    def get_nama(self):
        return self._nama
    def get_semester(self):
        return self._semester
    
    # Metode display_info
    def display_info(self):
        return f"NIM: {self._nim}, Nama: {self._nama}, Jurusan: {self._jurusan}, Semester: {self._semester}"
        
# --- Bagian 3: File I/O (CRUD Helper) ---

def read_data():
    """Membaca data dari file dan mengembalikannya sebagai list objek Mahasiswa."""
    data_list = []
    try:
        if not os.path.exists(FILE_PATH):
            return data_list
        with open(FILE_PATH, 'r') as f:
            for line in f:
                parts = line.strip().split(',')
                if len(parts) >= 4:
                    nim, nama, jurusan, semester_str = parts[:4]
                    semester = int(semester_str) 
                    mhs = Mahasiswa(nim, nama, jurusan, semester)
                    data_list.append(mhs)
    except ValueError:
        raise DataManagerError("Terjadi kesalahan format data (Semester bukan angka bulat) dalam file.")
    except Exception as e:
        raise DataManagerError(f"Error saat membaca data: {e}")
    return data_list

def save_data(data_list):
    """Menyimpan data list objek Mahasiswa ke file."""
    try:
        with open(FILE_PATH, 'w') as f:
            for mhs in data_list:
                line = f"{mhs.get_nim()},{mhs.get_nama()},{mhs._jurusan},{mhs._semester}"
                f.write(line + '\n')
    except Exception as e:
        raise DataManagerError(f"Gagal menyimpan data ke file: {e}")

# --- Bagian 4: Algoritma Sorting & Searching ---

def get_sort_key(mhs, key):
    # Helper untuk mendapatkan nilai atribut untuk sorting
    if key == '_nim': return mhs.get_nim()
    if key == '_nama': return mhs.get_nama()
    if key == '_semester': return mhs.get_semester() 
    return getattr(mhs, key)

def bubble_sort(data, key='_nim'):
    """Mengurutkan data menggunakan Bubble Sort (O(n^2))."""
    n = len(data)
    for i in range(n):
        for j in range(0, n - i - 1):
            if get_sort_key(data[j], key) > get_sort_key(data[j+1], key):
                data[j], data[j + 1] = data[j + 1], data[j]
    return data

def merge_sort(data, key='_nim'):
    """Mengurutkan data menggunakan Merge Sort (O(n log n))."""
    if len(data) > 1:
        mid = len(data) // 2
        L, R = data[:mid], data[mid:]
        
        merge_sort(L, key)
        merge_sort(R, key)

        i = j = k = 0
        while i < len(L) and j < len(R):
            if get_sort_key(L[i], key) < get_sort_key(R[j], key):
                data[k] = L[i]
                i += 1
            else:
                data[k] = R[j]
                j += 1
            k += 1

        while i < len(L):
            data[k] = L[i]
            i += 1
            k += 1

        while j < len(R):
            data[k] = R[j]
            j += 1
            k += 1
    return data

def sequential_search(data, target_value, key='_nim'):
    """Mencari data menggunakan Sequential Search (Linear Search) (O(n))."""
    results = []
    try:
        target_regex = re.compile(target_value, re.IGNORECASE)
    except re.error:
        target_regex = re.compile(re.escape(target_value), re.IGNORECASE)
        
    for mhs in data:
        # Menangani pencarian berdasarkan NIM, Nama, Jurusan, atau Semester
        search_attr = str(get_sort_key(mhs, key))
            
        if target_regex.search(search_attr):
            results.append(mhs)
    return results

def binary_search(data_sorted, target_nim):
    """Mencari data menggunakan Binary Search (O(log n)). Data harus terurut NIM."""
    low, high = 0, len(data_sorted) - 1
    
    while low <= high:
        mid = (low + high) // 2
        current_nim = data_sorted[mid].get_nim() 
        
        if current_nim == target_nim:
            return data_sorted[mid]
        elif current_nim < target_nim:
            low = mid + 1
        else:
            high = mid - 1
            
    return None

# --- Bagian 5: Validasi Regex & Input ---

NIM_REGEX = r'^\d{8,20}$'  # NIM harus angka 8-20 digit

def validate_input(nim, semester_str):
    """Melakukan validasi input NIM dan Semester."""
    if not re.match(NIM_REGEX, nim):
        return False, "NIM harus angka 8-20 digit."
    
    try:
        semester = int(semester_str)
        if semester < 1 or semester > 14: 
             return False, "Semester harus berupa angka bulat antara 1 hingga 14."
    except ValueError:
        return False, "Semester harus berupa angka bulat."
        
    return True, semester 

# --- Bagian 6: Email Sender ---

def send_data_email(sender_email, app_password, recipient_email, subject, body_content):
    """Mengirim email menggunakan SMTP."""
    
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, app_password)
        
        msg = EmailMessage()
        msg.set_content(body_content)
        msg['Subject'] = subject
        msg['From'] = sender_email
        msg['To'] = recipient_email
        
        server.send_message(msg)
        server.quit()
        
        return True, "Email berhasil dikirim!"
        
    except smtplib.AuthenticationError:
        raise DataManagerError("Gagal login SMTP. Periksa email atau Application Password Anda.")
    except smtplib.SMTPServerDisconnected:
        raise DataManagerError("Koneksi ke server email terputus.")
    except Exception as e:
        raise DataManagerError(f"Terjadi error saat mengirim email: {e}")

# --- Bagian 7: Fungsi Login & Auth ---

VALID_USERNAME = "admin"
VALID_PASSWORD = "123" 

def login_user(username, password):
    return username == VALID_USERNAME and password == VALID_PASSWORD

# --- Bagian 8: Fungsi Pemrosesan CSV ---

def process_csv_upload(uploaded_file):
    """Memproses file CSV yang diunggah secara toleran, memvalidasi data,
    dan mengembalikan list objek Mahasiswa baru serta daftar error per baris."""
    new_data_list = []
    errors = []

    try:
        # Pastikan posisi file berada di awal jika menerima file-like dari Streamlit
        try:
            if hasattr(uploaded_file, 'seek'):
                uploaded_file.seek(0)
        except Exception:
            pass

        # Baca semua kolom sebagai string supaya format angka tidak mengubah nilai
        try:
            df = pd.read_csv(uploaded_file, dtype=str, encoding='utf-8', on_bad_lines='skip')
        except TypeError:
            # untuk pandas versi lama that doesn't support on_bad_lines
            df = pd.read_csv(uploaded_file, dtype=str, encoding='utf-8', error_bad_lines=False)

        if df.empty:
            return new_data_list, ["File CSV kosong atau tidak bisa dibaca."]

        # Normalisasi nama kolom (case-insensitive)
        cols_map = {c.lower(): c for c in df.columns}
        required = ['nim', 'nama', 'jurusan', 'semester']
        if not all(r in cols_map for r in required):
            return new_data_list, [f"Error: File CSV harus memiliki kolom wajib: NIM, Nama, Jurusan, Semester (case-insensitive). Ditemukan: {list(df.columns)}"]

        for idx, row in df.iterrows():
            line_no = idx + 2
            try:
                nim_raw = row[cols_map['nim']]
                nama_raw = row[cols_map['nama']]
                jurusan_raw = row[cols_map['jurusan']]
                semester_raw = row[cols_map['semester']]

                # Normalisasi dan pembersihan
                nim = '' if pd.isna(nim_raw) else str(nim_raw).strip()
                # Hapus semua karakter non-digit pada NIM (toleran terhadap formatting)
                nim_digits = re.sub(r"\D", "", nim)
                if not nim_digits:
                    errors.append(f"Baris {line_no}: NIM kosong atau tidak valid: '{nim}'")
                    continue

                # Nama wajib
                nama = '' if pd.isna(nama_raw) else str(nama_raw).strip()
                if not nama:
                    errors.append(f"Baris {line_no} (NIM: {nim_digits}): Nama kosong.")
                    continue

                jurusan = '' if pd.isna(jurusan_raw) else str(jurusan_raw).strip()

                # Semester: coba konversi dari float/str ke int
                if pd.isna(semester_raw) or str(semester_raw).strip() == '':
                    errors.append(f"Baris {line_no} (NIM: {nim_digits}): Semester kosong.")
                    continue
                try:
                    # Jika semester diberikan sebagai float like 3.0, int(float(...)) akan bekerja
                    semester_val = int(float(str(semester_raw).strip()))
                except Exception:
                    errors.append(f"Baris {line_no} (NIM: {nim_digits}): Semester tidak valid: '{semester_raw}'")
                    continue

                # Validasi akhir menggunakan validate_input (mengharapkan nim digit dan semester)
                valid, result = validate_input(nim_digits, str(semester_val))
                if not valid:
                    errors.append(f"Baris {line_no} (NIM: {nim_digits}): {result}")
                    continue

                mhs = Mahasiswa(nim_digits, nama, jurusan, semester_val)
                new_data_list.append(mhs)

            except Exception as row_error:
                errors.append(f"Baris {line_no}: Gagal memproses - {str(row_error)}")

    except Exception as e:
        errors.append(f"Gagal memproses file CSV: {e}")

    return new_data_list, errors

# --- Bagian 9: Streamlit GUI & Logic Utama ---

st.set_page_config(layout="wide", page_title="Manajemen Data Mahasiswa")

# Inisialisasi session state (tidak ada perubahan)
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'mahasiswa_data' not in st.session_state:
    try:
        st.session_state['mahasiswa_data'] = read_data()
    except DataManagerError as e:
        st.error(f"Gagal memuat data awal: {e}")
        st.session_state['mahasiswa_data'] = []

# --- Helper Display ---
def display_mahasiswa_table(data_list):
    """Helper function untuk menampilkan data dalam bentuk tabel."""
    display_data = []
    for mhs in data_list:
        info = {
            "NIM": mhs.get_nim(), 
            "Nama": mhs.get_nama(), 
            "Jurusan": mhs._jurusan, 
            "Semester": mhs._semester, 
        }
        display_data.append(info)
    
    df = pd.DataFrame(display_data)
    st.dataframe(df, use_container_width=True)

# --- Halaman Login ---
def login_page():
    import base64
    
    # Load dan encode gambar ke base64
    try:
        with open("unpamgedung.jpg", "rb") as img_file:
            img_base64 = base64.b64encode(img_file.read()).decode()
        bg_image = f"data:image/jpeg;base64,{img_base64}"
    except:
        # Fallback ke gradient jika gambar tidak ditemukan
        bg_image = None
    
    # Custom CSS untuk background dan styling
    if bg_image:
        css = f"""
        <style>
            /* Background dengan gambar */
            [data-testid="stAppViewContainer"] {{
                position: relative;
                z-index: 1;
                background-image: url('{bg_image}');
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
            }}
            
            /* Overlay gelap - berada di belakang app dan tidak menangkap klik */
            [data-testid="stAppViewContainer"]::after {{
                content: '';
                position: fixed;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: rgba(0, 0, 0, 0.5);
                z-index: -1;
                pointer-events: none;
            }}
        """
    else:
        css = """
        <style>
            [data-testid="stAppViewContainer"] {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            }}
        """
    
    css += """
        [data-testid="stSidebar"] {
            background: rgba(102, 126, 234, 0.1);
        }
        
        /* Styling untuk main content */
        [data-testid="stMainBlockContainer"] {
            background: transparent;
        }
        
        /* Styling untuk form elements */
        .stTextInput > div > div > input {
            background-color: black;
            border: 1px solid #667eea;
            border-radius: 20px;
        }
        
        .stButton > button {
            color: white;
            border: none;
            border-radius: 10px;
            font-weight: bold;
            padding: 15px 20px;
            capacity: 0.2;
            transition: all 0.8s ease;
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        }
        
        .stButton > button:hover {
            transform: scale(1.05);
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }
        
        /* Styling untuk title dan subtitle */
        h1, h2, h3 {
            color: white;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
        }
        

    </style>
    """
    
    st.markdown(css, unsafe_allow_html=True)
    
    st.title("Halaman Login")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown('<div style="font-size:13px; color:white; margin-bottom:0.25rem">Database ini dibuat oleh: Davrielle Saddad Eko Saputra / 21011400085</div>', unsafe_allow_html=True)
        username = st.text_input("Username", key="login_user", placeholder="Masukkan username")
        password = st.text_input("Password", type="password", key="login_pass", placeholder="Masukkan password")
        
        if st.button("Login", use_container_width=True):
            if login_user(username, password):
                st.session_state['logged_in'] = True
                st.success("✅ Login Berhasil!")
                time.sleep(1)
                st.rerun()
            else:
                st.error("❌ Username atau Password salah.")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="text-align: center; color: white; margin-top: 100px;">
            <h2> Sistem Manajemen Data Mahasiswa</h2>
            <p style="font-size: 18px; margin-top: 20px;">
                Kelola data mahasiswa dengan mudah dan efisien
            </p>
            <hr style="border: 2px solid rgba(255,255,255,0.3); margin: 30px 0;">
            <p style="font-size: 16px;"> Fitur Unggulan:</p>
            <ul style="text-align: left; display: inline-block;">
                <li> Input & Edit Data</li>
                <li> Import CSV</li>
                <li> Pencarian & Sortir</li>
                <li> Kirim via Email</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# --- Halaman Input Data Baru (Create/Edit) ---
def input_data_page():
    st.header("➕ Input Data Mahasiswa")
    
    with st.form("input_form"):
        st.subheader("Detail Mahasiswa")
        nim = st.text_input("NIM", help="NIM harus angka 8-20 digit")
        nama = st.text_input("Nama Lengkap")
        jurusan = st.selectbox("Jurusan", ["Teknik Informatika", "Sistem Informasi", "Ilmu Komputer"])
        semester_str = st.text_input("Semester", help="Contoh: 3 (angka bulat)") 
        
        submitted = st.form_submit_button("Simpan Data")
        
        if submitted:
            valid, result = validate_input(nim, semester_str) 
            
            if valid:
                semester = result 
                
                if any(mhs.get_nim() == nim for mhs in st.session_state['mahasiswa_data']):
                    st.error(f"NIM {nim} sudah ada dalam database.")
                else:
                    try:
                        new_mhs = Mahasiswa(nim, nama, jurusan, semester)
                        st.session_state['mahasiswa_data'].append(new_mhs)
                        save_data(st.session_state['mahasiswa_data'])
                        st.success(f"Data Mahasiswa {nama} (NIM: {nim}) berhasil ditambahkan!")
                    except DataManagerError as e:
                        st.error(f"Gagal menyimpan data: {e}")
            else:
                st.error(f"Validasi Gagal: {result}")
                
# --- Halaman Database Utama (Read/Update/Delete) ---
def show_database_page():
    st.header("📚 Database Utama Mahasiswa")
    
    if st.session_state['mahasiswa_data']:
        display_mahasiswa_table(st.session_state['mahasiswa_data'])
    else:
        st.info("Database kosong. Silakan tambahkan data baru.")

    st.subheader("🗑️ Hapus Data")
    
    nim_target_del = st.text_input("NIM Mahasiswa yang akan **Dihapus**:")
    if st.button("Hapus Data", key="delete_btn"):
        try:
            initial_count = len(st.session_state['mahasiswa_data'])
            st.session_state['mahasiswa_data'] = [
                mhs for mhs in st.session_state['mahasiswa_data'] if mhs.get_nim() != nim_target_del
            ]
            
            if len(st.session_state['mahasiswa_data']) < initial_count:
                save_data(st.session_state['mahasiswa_data'])
                st.success(f"Data Mahasiswa dengan NIM {nim_target_del} berhasil dihapus.")
                st.rerun()
            else:
                st.warning(f"NIM {nim_target_del} tidak ditemukan.")
        except DataManagerError as e:
            st.error(f"Gagal menghapus data: {e}")
            
# --- Halaman Import Data CSV ---
def import_csv_page():
    st.header("📤 Import Data dari File CSV")
    
    st.markdown("""
    **Format CSV yang diterima:**
    * Wajib memiliki kolom: `NIM`, `Nama`, `Jurusan`, `Semester`.
    * NIM harus 10 digit, Semester harus angka bulat antara 1 dan 14.
    """)

    uploaded_file = st.file_uploader("Pilih file CSV", type=["csv"])

    if uploaded_file is not None:
        st.subheader("Pratinjau Data yang Diunggah")
        
        col_prev, col_act = st.columns([1, 2])
        
        with col_prev:
            df_preview = pd.read_csv(uploaded_file)
            st.dataframe(df_preview.head(), use_container_width=True)
            try:
                if hasattr(uploaded_file, 'seek'):
                    uploaded_file.seek(0)
            except Exception:
                pass
            
        with col_act:
            if st.button("Proses dan Import Data", type="primary"):
                with st.spinner('Memproses dan memvalidasi data CSV...'):
                    try:
                        if hasattr(uploaded_file, 'seek'):
                            uploaded_file.seek(0)
                    except Exception:
                        pass
                    new_mahasiswa_list, errors = process_csv_upload(uploaded_file)
                
                if errors:
                    st.error("Gagal memvalidasi beberapa data. Import dibatalkan untuk data yang salah.")
                    for error in errors:
                        st.text(error)
                    return

                existing_nims = {mhs.get_nim() for mhs in st.session_state['mahasiswa_data']}
                imported_count = 0
                duplicate_count = 0
                
                for mhs in new_mahasiswa_list:
                    if mhs.get_nim() not in existing_nims:
                        st.session_state['mahasiswa_data'].append(mhs)
                        imported_count += 1
                    else:
                        duplicate_count += 1
                
                try:
                    save_data(st.session_state['mahasiswa_data'])
                    st.success(f"✅ Impor Berhasil! Ditambahkan {imported_count} data baru.")
                    if duplicate_count > 0:
                        st.warning(f"{duplicate_count} data diabaikan karena NIM sudah ada di database.")
                    st.balloons()
                    st.rerun()
                except DataManagerError as e:
                    st.error(f"Gagal menyimpan data ke file: {e}")
                    
# --- Halaman Pencarian & Pengurutan ---
def search_sort_page():
    st.header("🔍 Pencarian & Pengurutan Data")
    
    data = st.session_state['mahasiswa_data']
    
    if not data:
        st.info("Tidak ada data untuk diurutkan atau dicari.")
        return

    # --- Pengurutan (Sorting) ---
    st.subheader("Sortir Data")
    col_sort1, col_sort2 = st.columns(2)
    
    with col_sort1:
        sort_by = st.selectbox("Urutkan Berdasarkan:", ["NIM", "Nama", "Jurusan", "Semester"]) 
        sort_algo = st.selectbox("Pilih Algoritma Sortir:", ["Merge Sort (O(n log n))", "Bubble Sort (O(n^2))"])
        
    key_map = {"NIM": "_nim", "Nama": "_nama", "Jurusan": "_jurusan", "Semester": "_semester"} 
    key = key_map[sort_by]
    
    data_to_sort = list(data)
    
    if sort_algo == "Merge Sort (O(n log n))":
        sorted_data = merge_sort(data_to_sort, key=key)
        st.markdown("Merge Sort memiliki kompleksitas $O(n \log n)$, yang sangat efisien untuk data besar.")
    else: # Bubble Sort
        sorted_data = bubble_sort(data_to_sort, key=key)
        st.markdown("Bubble Sort memiliki kompleksitas $O(n^2)$, yang umumnya lebih lambat untuk data besar.")
        
    st.markdown("##### Hasil Pengurutan:")
    display_mahasiswa_table(sorted_data)
    
    st.markdown("---")
    
    # --- Pencarian (Searching) ---
    st.subheader("Cari Data")
    col_search1, col_search2 = st.columns(2)
    
    with col_search1:
        search_type = st.radio("Metode Pencarian:", ["Sequential Search", "Binary Search (NIM Saja)"])
    
    with col_search2:
        search_key = st.selectbox("Cari Berdasarkan:", ["NIM", "Nama", "Jurusan", "Semester"]) 
        search_term = st.text_input("Masukkan Kata Kunci/NIM:", key="search_input")
        
    key_search_map = {"NIM": "_nim", "Nama": "_nama", "Jurusan": "_jurusan", "Semester": "_semester"}
    key_s = key_search_map[search_key]
    
    search_results = []
    if search_term:
        if search_type == "Sequential Search":
            search_results = sequential_search(data, search_term, key=key_s)
            st.markdown("Sequential Search (Linear Search) memeriksa setiap elemen secara berurutan, kompleksitas $O(n)$.")
        
        elif search_type == "Binary Search (NIM Saja)":
            if key_s != '_nim':
                st.warning("Binary Search hanya efektif jika mencari berdasarkan NIM (dan data diurutkan NIM), kompleksitas $O(\log n)$.")
            else:
                data_sorted_nim = merge_sort(list(data), key='_nim') 
                result = binary_search(data_sorted_nim, search_term)
                if result:
                    search_results = [result]
                st.markdown("Binary Search memerlukan data terurut dan memiliki kompleksitas $O(\log n)$.")
    
    st.markdown("##### Hasil Pencarian:")
    if search_results:
        display_mahasiswa_table(search_results)
    elif search_term:
        st.warning("Data tidak ditemukan.")

# --- Halaman Email Sender ---
def email_sender_page():
    st.header("📧 Kirim Data via Email")
    st.info("Pastikan Anda menggunakan **Application Password** jika menggunakan Gmail, bukan password akun utama.")
    
    data_to_send = st.session_state['mahasiswa_data']
    
    if not data_to_send:
        st.warning("Tidak ada data dalam database untuk dikirim.")
        return

    # Siapkan konten email
    body_content = "Laporan Data Mahasiswa:\n\n"
    for mhs in data_to_send:
        body_content += f"- {mhs.display_info()}\n" 
        
    with st.form("email_form"):
        sender_email = st.text_input("Email Pengirim (Anda)", help="Contoh: user@gmail.com")
        app_password = st.text_input("App Password Pengirim", type="password", help="Dapatkan dari pengaturan keamanan akun Google Anda.")
        recipient_email = st.text_input("Email Penerima")
        subject = st.text_input("Subjek Email", value="Laporan Database Mahasiswa")
        
        st.text_area("Pratinjau Konten Email:", value=body_content, height=200, disabled=True)
        
        submitted = st.form_submit_button("Kirim Data via Email")
        
        if submitted:
            try:
                with st.spinner('Mengirim email...'):
                    success, msg = send_data_email(sender_email, app_password, recipient_email, subject, body_content)
                if success:
                    st.success(msg)
            except DataManagerError as e:
                st.error(f"Gagal Kirim Email: {e}")

# --- Struktur Aplikasi Utama ---
def main_app():
    # CUSTOM CSS untuk membuat tombol menjadi merah
    st.markdown(
        """
        <style>
        .stButton button {
            background-color: cobalt;
            color: white; 
            border: 1px solid white;
        }
        .stButton button:hover {
            background-color: #FF0000; 
            border: 1px solid #FF0000;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    
    # Sidebar untuk Navigasi
    st.sidebar.title("Navigasi")
    page = st.sidebar.radio("Pilih Halaman", ["Database Utama", "Input Data Baru", "Import Data CSV", "Pencarian & Pengurutan", "Kirim Data via Email"])
    
    st.sidebar.markdown("---")
    # Tombol Logout TANPA parameter 'type', karena kita menggunakan CSS kustom
    st.sidebar.button("Logout", on_click=lambda: st.session_state.update({'logged_in': False}))

    if page == "Database Utama":
        show_database_page()
    elif page == "Input Data Baru":
        input_data_page()
    elif page == "Import Data CSV":
        import_csv_page()
    elif page == "Pencarian & Pengurutan":
        search_sort_page()
    elif page == "Kirim Data via Email":
        email_sender_page()

# --- Entry Point ---
if __name__ == "__main__":
    if st.session_state['logged_in']:
        main_app()
    else:
        login_page()
