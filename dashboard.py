from PySide6.QtCore import QPropertyAnimation, Qt, QDate
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QStackedWidget,
    QLabel, QFrame, QApplication
)
from siswa import DataSiswa
from database import create_table
from absen_siswa import AbsenSiswa
from nilai_siswa import NilaiSiswa
from home import HomePage
from jadwal import JadwalPelajaran
from jurnal_guru import JurnalGuru


class DashboardWindow(QMainWindow):
    # Inisialisasi Dashboard Utama
    def __init__(self):
        """Inisialisasi jendela dashboard utama."""
        super().__init__()
        self.setWindowTitle("ALAGAD")
        self.resize(1200, 700)
        
        # State Mode Gelap
        self.dark_mode = False

        # ✅ BUAT DATABASE SAAT DASHBOARD DIBUKA
        create_table()

        # ===== MAIN WIDGET =====
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ===== HEADER =====
        self.header = QFrame()
        self.header.setFixedHeight(60)
        header_layout = QHBoxLayout(self.header)
        
        self.lbl_brand = QLabel("ALAGAD")
        self.lbl_brand.setStyleSheet("font-size: 18px; font-weight: bold; margin-left:10px;")
        
        # Tanggal & Logout
        current_date_obj = QDate.currentDate()
        current_date_str = current_date_obj.toString("dddd, d MMMM yyyy")
        self.lbl_date = QLabel(current_date_str)
        self.lbl_date.setStyleSheet("margin-right: 15px;")

        # Automated Semester Logic
        month = current_date_obj.month()
        year = current_date_obj.year()
        if month >= 7: # Juli - Desember
            semester = "Semester Ganjil"
            ajaran = f"{year}/{year+1}"
        else: # Januari - Juni
            semester = "Semester Genap"
            ajaran = f"{year-1}/{year}"
            
        semester_text = f"{semester} {ajaran}"
        self.lbl_semester = QLabel(semester_text)
        self.lbl_semester.setStyleSheet("font-weight: bold; margin-right: 15px; color: #1976D2;")
        
        # Tombol Toggle Dark Mode
        self.btn_theme = QPushButton("🌙")
        self.btn_theme.setCursor(Qt.PointingHandCursor)
        self.btn_theme.setFixedSize(40, 30)
        self.btn_theme.setStyleSheet("border: none; font-size: 16px;")
        self.btn_theme.clicked.connect(self.toggle_theme)

        btn_logout = QPushButton("Keluar")
        btn_logout.setCursor(Qt.PointingHandCursor)
        btn_logout.setStyleSheet("""
            QPushButton {
                color: #D32F2F;
                border: none;
                font-weight: bold;
                background: transparent;
            }
            QPushButton:hover { text-decoration: underline; }
        """)
        btn_logout.clicked.connect(self.close)

        header_layout.addWidget(self.lbl_brand)
        header_layout.addStretch()
        header_layout.addWidget(self.lbl_semester)
        header_layout.addWidget(self.btn_theme)
        header_layout.addWidget(self.lbl_date)
        header_layout.addWidget(btn_logout)
        
        main_layout.addWidget(self.header)

        # ===== CONTENT BODY (SIDEBAR + STACK) =====
        body_widget = QWidget()
        body_layout = QHBoxLayout(body_widget)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        # ===== SIDEBAR =====
        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(240)
        
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        sidebar_layout.setSpacing(10)

        # Helper function for sidebar buttons
        # Membuat Tombol Sidebar
        def create_sidebar_btn(text, icon_text=""):
            """Membuat tombol sidebar dengan gaya khusus."""
            btn = QPushButton(f"  {icon_text}  {text}")
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedHeight(45)
            # Styling handled by apply_theme
            return btn

        self.btn_home = create_sidebar_btn("Dashboard", "📊")
        self.btn_home.setChecked(True)
        self.btn_siswa = create_sidebar_btn("Data Siswa", "👥")
        self.btn_absen = create_sidebar_btn("Absen Siswa", "📅")
        self.btn_nilai = create_sidebar_btn("Nilai Siswa", "📝")
        self.btn_jadwal = create_sidebar_btn("Jadwal Pelajaran", "🗓️")
        self.btn_jurnal = create_sidebar_btn("Agenda Mengajar", "📖")

        sidebar_layout.addWidget(self.btn_home)
        sidebar_layout.addWidget(self.btn_siswa)
        sidebar_layout.addWidget(self.btn_absen)
        sidebar_layout.addWidget(self.btn_nilai)
        sidebar_layout.addWidget(self.btn_jadwal)
        sidebar_layout.addWidget(self.btn_jurnal)
        sidebar_layout.addStretch()

        body_layout.addWidget(self.sidebar)

        # ===== CENTRAL CONTENT (STACK) =====
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(20, 20, 20, 20)

        self.stack = QStackedWidget()

        self.page_home = HomePage()
        self.page_siswa = DataSiswa()
        self.page_absen = AbsenSiswa()
        self.page_nilai = NilaiSiswa()
        self.page_jadwal = JadwalPelajaran()
        self.page_jurnal = JurnalGuru()

        self.stack.addWidget(self.page_home)   # Index 0
        self.stack.addWidget(self.page_siswa)  # Index 1
        self.stack.addWidget(self.page_absen)  # Index 2
        self.stack.addWidget(self.page_nilai)  # Index 3
        self.stack.addWidget(self.page_jadwal) # Index 4
        self.stack.addWidget(self.page_jurnal) # Index 5

        content_layout.addWidget(self.stack)
        body_layout.addWidget(content_area)

        main_layout.addWidget(body_widget)

        # ===== CONNECT BUTTONS =====
        self.btn_home.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.btn_siswa.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        self.btn_absen.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        self.btn_nilai.clicked.connect(lambda: self.stack.setCurrentIndex(3))
        self.btn_jadwal.clicked.connect(lambda: self.stack.setCurrentIndex(4))
        self.btn_jurnal.clicked.connect(lambda: self.stack.setCurrentIndex(5))
        
        # Apply Theme Awal
        self.apply_theme()

    # Mengubah Tema Aplikasi (Gelap/Terang)
    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    # Menerapkan Tema ke Seluruh Aplikasi
    def apply_theme(self):
        if self.dark_mode:
            # DARK MODE
            self.btn_theme.setText("☀️")
            bg_color = "#121212"
            panel_color = "#1E1E1E"
            text_color = "#E0E0E0"
            border_color = "#333333"
            accent_color = "#90CAF9" # Lighter blue
            hover_color = "#2C2C2C"
            checked_color = "#263238"
            
            self.header.setStyleSheet(f"background-color: {panel_color}; border-bottom: 1px solid {border_color};")
            self.sidebar.setStyleSheet(f"background-color: {panel_color}; border-right: 1px solid {border_color};")
            self.lbl_brand.setStyleSheet(f"color: {accent_color}; font-size: 18px; font-weight: bold; margin-left:10px;")
            self.lbl_date.setStyleSheet(f"color: {text_color}; margin-right: 15px;")
            self.lbl_semester.setStyleSheet(f"color: {accent_color}; font-weight: bold; margin-right: 15px;")
            self.setStyleSheet(f"background-color: {bg_color}; color: {text_color};")
            
            # Update Children Themes
            mode = "dark"
            self.page_siswa.apply_theme(mode)
            self.page_nilai.apply_theme(mode)
            self.page_jurnal.apply_theme(mode)
            self.page_absen.apply_theme(mode)
            self.page_absen.apply_theme(mode)
            self.page_home.apply_theme(mode)
            self.page_jadwal.apply_theme(mode)
            # Add apply_theme needed for Absen and Jadwal later if they have cards
            
            # Update app-wide stylesheet for common widgets (very important for inputs/tables)
            app_style = f"""
                QWidget {{ background-color: {bg_color}; color: {text_color}; }}
                QFrame {{ background-color: {panel_color}; }}
                QLabel {{ color: {text_color}; }}
                QLineEdit, QComboBox, QDateEdit, QTimeEdit, QSpinBox {{
                    background-color: #2C2C2C;
                    color: white;
                    border: 1px solid #555;
                    border-radius: 4px;
                    padding: 5px;
                }}
                QTableWidget {{
                    background-color: #1E1E1E;
                    color: white;
                    gridline-color: #444;
                    selection-background-color: {accent_color};
                    selection-color: black;
                }}
                QHeaderView::section {{
                    background-color: #333;
                    color: white;
                    border: 1px solid #555;
                    padding: 4px;
                }}
                QPushButton {{
                    background-color: {accent_color};
                    color: black;
                    border-radius: 5px;
                    padding: 6px;
                    font-weight: bold;
                }}
                QPushButton:hover {{ background-color: #64B5F6; }}
            """
            
        else:
            # LIGHT MODE
            self.btn_theme.setText("🌙")
            bg_color = "#F8F9FA"  
            panel_color = "white"   
            text_color = "#333333"
            border_color = "#E0E0E0"
            accent_color = "#1976D2" # Darker blue
            hover_color = "#F5F6FA"
            checked_color = "#E3F2FD"

            self.header.setStyleSheet(f"background-color: {panel_color}; border-bottom: 1px solid {border_color};")
            self.sidebar.setStyleSheet(f"background-color: {panel_color}; border-right: 1px solid {border_color};")
            self.lbl_brand.setStyleSheet(f"color: {accent_color}; font-size: 18px; font-weight: bold; margin-left:10px;")
            self.lbl_date.setStyleSheet(f"color: #757575; margin-right: 15px;")
            self.lbl_semester.setStyleSheet(f"color: {accent_color}; font-weight: bold; margin-right: 15px;")
            self.setStyleSheet(f"background-color: {bg_color}; color: {text_color};")
            
            # Update Children Themes
            mode = "light"
            self.page_siswa.apply_theme(mode)
            self.page_nilai.apply_theme(mode)
            self.page_jurnal.apply_theme(mode)
            self.page_absen.apply_theme(mode)
            self.page_absen.apply_theme(mode)
            self.page_home.apply_theme(mode)
            self.page_jadwal.apply_theme(mode)
            
            # App-wide light style
            app_style = f"""
                QWidget {{ background-color: {bg_color}; color: {text_color}; }}
                QFrame {{ background-color: {panel_color}; }}
                QLabel {{ color: {text_color}; }}
                QLineEdit, QComboBox, QDateEdit, QTimeEdit, QSpinBox {{
                    background-color: white;
                    color: black;
                    border: 1px solid #CCC;
                    border-radius: 4px;
                    padding: 5px;
                }}
                QTableWidget {{
                    background-color: white;
                    color: black;
                    gridline-color: #DDD;
                    selection-background-color: {accent_color};
                    selection-color: white;
                }}
                QHeaderView::section {{
                    background-color: #EEE;
                    color: black;
                    border: 1px solid #CCC;
                    padding: 4px;
                }}
                QPushButton {{
                    background-color: {accent_color};
                    color: white;
                    border-radius: 5px;
                    padding: 6px;
                    font-weight: bold;
                }}
                QPushButton:hover {{ background-color: #1565C0; }}
            """

        # Update Sidebar Buttons Style Dynamically
        sidebar_btn_style = f"""
            QPushButton {{
                text-align: left;
                padding-left: 15px;
                border: none;
                border-radius: 8px;
                color: {text_color};
                font-size: 14px;
                background-color: transparent;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
            QPushButton:checked {{
                background-color: {checked_color};
                color: {accent_color};
                font-weight: bold;
            }}
        """
        
        for btn in [self.btn_home, self.btn_siswa, self.btn_absen, self.btn_nilai, self.btn_jadwal, self.btn_jurnal]:
             btn.setStyleSheet(sidebar_btn_style)
             
        # Apply global style to specific widgets if needed, or set on container
        # Note: setting styleSheet on MainWindow might cascade too aggressively or not enough. 
        # Ideally, we set a global stylesheet on QApplication, but we are inside MainWindow.
        # Let's try cascading from self. But we need to be careful not to break specific overrides.
        # Ideally we don't overwrite the whole app style from here, but for this scale it's fine.
        
        # We will set the "Central Widget" style to handle the bulk of pages
        self.centralWidget().setStyleSheet(app_style)
        
        # Re-apply specific overrides for Header/Sidebar to ensure they stick
        self.header.setStyleSheet(f"background-color: {panel_color}; border-bottom: 1px solid {border_color};")
        self.sidebar.setStyleSheet(f"background-color: {panel_color}; border-right: 1px solid {border_color};")

