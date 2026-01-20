# Aplikasi Akademik Guru (ALAGAD)

Aplikasi desktop untuk manajemen data siswa, nilai, dan jadwal guru.

## Fitur
- Manajemen Data Siswa
- Input dan Rekap Nilai (Export ke Excel)
- Jurnal Harian Guru
- Absensi Siswa
- Jadwal Pelajaran

## Persyaratan
- Python 3.8 atau lebih baru.

## Instalasi

1.  Buka terminal atau command prompt.
2.  Arahkan ke folder proyek ini.
3.  Install library yang dibutuhkan dengan perintah:

    ```bash
    pip install -r requirements.txt
    ```

## Cara Menjalankan

Jalankan file `main.py` untuk memulai aplikasi:

```bash
python main.py
```

## Akun Default
Jika belum memiliki akun, aplikasi akan membuat akun default (atau Anda bisa mendaftar lewat tombol Register):
- **Username**: guru
- **Password**: 123456

## Struktur Project
- `main.py`: Entry point aplikasi.
- `login.py`: Halaman login dan register.
- `dashboard.py`: Menu utama.
- `database.py`: Koneksi dan setup database SQLite.
- `*.py`: Modul fitur lainnya.
