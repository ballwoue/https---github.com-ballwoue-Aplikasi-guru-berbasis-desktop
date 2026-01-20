import sqlite3

import os

# Koneksi Database
# Menghubungkan ke Database SQLite
def connect_db():
    """Membuat koneksi ke database SQLite."""
    # Gunakan path absolut agar database selalu dibuat di folder aplikasi
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, "database.db")
    return sqlite3.connect(db_path)

# Membuat Tabel Database
# Membuat Struktur Tabel di Database
def create_table():
    """Membuat tabel siswa dan nilai jika belum ada."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS siswa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            jk TEXT NOT NULL,
            nis TEXT,
            tempat_lahir TEXT,
            tanggal_lahir TEXT,
            alamat TEXT,
            kelas TEXT
        )
    """)
    
    # Simple migration for existing tables
    new_columns = [
        ("nis", "TEXT"),
        ("tempat_lahir", "TEXT"),
        ("tanggal_lahir", "TEXT"),
        ("alamat", "TEXT"),
        ("kelas", "TEXT")
    ]
    for col_name, col_type in new_columns:
        try:
            cursor.execute(f"ALTER TABLE siswa ADD COLUMN {col_name} {col_type}")
        except sqlite3.OperationalError:
            pass # Column likely exists
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS nilai (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            mapel TEXT NOT NULL,
            harian1 INTEGER,
            harian2 INTEGER,
            harian3 INTEGER,
            uts INTEGER,
            uas INTEGER,
            nilai_akhir INTEGER NOT NULL,
            grade TEXT NOT NULL
        )
    """)
    
    # Simple migration for nilai table
    nilai_columns = [
        ("harian1", "INTEGER"),
        ("harian2", "INTEGER"),
        ("harian3", "INTEGER"),
        ("uts", "INTEGER"),
        ("uas", "INTEGER"),
        ("nilai_akhir", "INTEGER")
    ]
    for col_name, col_type in nilai_columns:
        try:
            cursor.execute(f"ALTER TABLE nilai ADD COLUMN {col_name} {col_type}")
        except sqlite3.OperationalError:
            pass # Column likely exists
            
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS absensi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            tanggal TEXT NOT NULL,
            keterangan TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jurnal_guru (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT NOT NULL,
            kelas TEXT NOT NULL,
            mapel TEXT NOT NULL,
            materi TEXT NOT NULL,
            halaman TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jadwal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hari TEXT NOT NULL,
            jam_mulai TEXT NOT NULL,
            jam_selesai TEXT NOT NULL,
            mata_pelajaran TEXT NOT NULL,
            kelas TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS silabus (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            materi TEXT NOT NULL,
            keterangan TEXT,
            status INTEGER DEFAULT 0
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agenda (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT NOT NULL,
            judul TEXT NOT NULL,
            isi TEXT NOT NULL,
            kategori TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pengaturan (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    
    # Default settings if not exist
    cursor.execute("INSERT OR IGNORE INTO pengaturan (key, value) VALUES ('nama_sekolah', 'Sekolah Menengah Atas')")
    cursor.execute("INSERT OR IGNORE INTO pengaturan (key, value) VALUES ('alamat_sekolah', 'Jl. Pendidikan No. 1')")
    cursor.execute("INSERT OR IGNORE INTO pengaturan (key, value) VALUES ('tahun_ajaran', '2025/2026')")
    cursor.execute("INSERT OR IGNORE INTO pengaturan (key, value) VALUES ('password_guru', '123456')")

    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    
    # Create default user if not exists (so we don't lock out the user)
    cursor.execute("SELECT * FROM users WHERE username='guru'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (username, password) VALUES ('guru', '123456')")

    conn.commit()
    conn.close()

# Mendaftarkan User Baru ke Database
def register_user(username, password):
    """Medaftar user baru. Return True jika sukses, False jika username sudah ada."""
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

# Memeriksa Kredensial Login User
def check_login(username, password):
    """Memeriksa login user. Return True jika valid."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE LOWER(username)=LOWER(?) AND password=?", (username, password))
    user = cursor.fetchone()
    conn.close()
    return user is not None
