from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout, QFrame, QSizePolicy
)
from PySide6.QtCore import Qt, QDate
from database import connect_db

class CardWidget(QFrame):
    # Inisialisasi Kartu Widget
    def __init__(self, title, value, gradient_style):
        """Inisialisasi widget kartu informasi."""
        super().__init__()
        self.setStyleSheet(f"""
            QFrame {{
                background: {gradient_style};
                border-radius: 15px;
                color: white;
            }}
        """)
        self.setMinimumHeight(160) # Taller cards
        # self.setFixedSize(300, 140) # Allow resize
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("font-size: 16px; font-weight: bold; background: transparent;")
        
        lbl_value = QLabel(value)
        lbl_value.setStyleSheet("font-size: 36px; font-weight: bold; margin-top: 10px; background: transparent;")
        
        layout.addWidget(lbl_title)
        layout.addWidget(lbl_value)
        layout.addStretch()

class HomePage(QWidget):
    # Inisialisasi Halaman Utama Dashboard
    def __init__(self):
        """Inisialisasi halaman beranda dashboard."""
        super().__init__()

        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignTop)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(20)

        # Title
        self.title = QLabel("Dashboard")
        # Style handles by apply_theme
        main_layout.addWidget(self.title)

        # Cards Layout
        cards_layout = QGridLayout()
        cards_layout.setSpacing(20)

        # Fetch Data
        total_siswa = self.get_total_siswa()

        # 1. Total Siswa (Blue/Purple Gradient)
        card1 = CardWidget(
            "Total Siswa", 
            str(total_siswa),
            "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #5C6BC0, stop:1 #3949AB)"
        )

        # 2. Kehadiran Hari Ini (Pink gradient)
        kehadiran_str = self.get_kehadiran_today()
        card2 = CardWidget(
            "Kehadiran Hari Ini", 
            kehadiran_str, 
            "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #F48FB1, stop:1 #EC407A)"
        )

        # 3. Tahun Pelajaran (Cyan/Blue gradient)
        card3 = CardWidget(
            "Tahun Pelajaran", 
            "2025/2026", 
            "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #4DD0E1, stop:1 #00BCD4)"
        )

        # 4. Semester (Green gradient)
        card4 = CardWidget(
            "Semester", 
            "Genap", 
            "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #69F0AE, stop:1 #00E676)"
        )

        cards_layout.addWidget(card1, 0, 0)
        cards_layout.addWidget(card2, 0, 1)
        cards_layout.addWidget(card3, 1, 0)
        cards_layout.addWidget(card4, 1, 1)

        # Align cards to left-top
        # Align cards to top, let them expand
        cards_layout.setAlignment(Qt.AlignTop)
        
        main_layout.addLayout(cards_layout)
        main_layout.addStretch()

        self.apply_theme("light")

    # Menerapkan Tema ke Halaman
    def apply_theme(self, mode):
        """Menerapkan tema light/dark."""
        if mode == "dark":
            text_color = "#ffffff"
        else:
            text_color = "#333333"
            
        self.title.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {text_color};")


    # Mengambil Total Siswa dari Database
    def get_total_siswa(self):
        """Mengambil jumlah total siswa dari database."""
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM siswa")
            count = cursor.fetchone()[0]
            conn.close()
            return count
        except:
            return 0

    # Menghitung Persentase Kehadiran Hari Ini
    def get_kehadiran_today(self):
        """Menghitung persentase kehadiran hari ini."""
        try:
            conn = connect_db()
            cursor = conn.cursor()
            
            # Total Siswa
            cursor.execute("SELECT COUNT(*) FROM siswa")
            total_siswa = cursor.fetchone()[0]
            
            if total_siswa == 0:
                conn.close()
                return "0%"
            
            # Siswa Hadir Hari Ini
            today = QDate.currentDate().toString("yyyy-MM-dd")
            cursor.execute("SELECT COUNT(*) FROM absensi WHERE tanggal=? AND keterangan='Hadir'", (today,))
            hadir = cursor.fetchone()[0]
            
            conn.close()
            
            if hadir >= total_siswa:
                return "100%"
            
            persen = (hadir / total_siswa) * 100
            return f"{min(100, round(persen))}%"
        except Exception as e:
            print(f"Error attendance: {e}")
            return "0%"
