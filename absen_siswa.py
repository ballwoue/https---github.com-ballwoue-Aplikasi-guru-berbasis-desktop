from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem,
    QComboBox, QPushButton, QMessageBox, QDateEdit, QHeaderView, QLineEdit
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor
from database import connect_db


class NoScrollComboBox(QComboBox):
    # Inisialisasi ComboBox Custom Tanpa Scroll
    def __init__(self, parent=None):
        """Inisialisasi combo box khusus yang menonaktifkan scroll wheel."""
        super().__init__(parent)
        self.setFocusPolicy(Qt.StrongFocus)

    # Menangani Event Scroll Mouse
    def wheelEvent(self, event):
        """Mengabaikan event scroll wheel untuk mencegah perubahan nilai yang tidak disengaja."""
        # Ignore wheel event to prevent accidental scrolling
        event.ignore()

class AbsenSiswa(QWidget):
    # Inisialisasi Halaman Absensi Siswa
    def __init__(self):
        """Inisialisasi halaman absensi siswa."""
        super().__init__()

        # Main Layout
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # === CARD 1: INPUT ABSENSI ===
        self.card_input = QWidget()
        
        layout_input = QVBoxLayout(self.card_input)
        layout_input.setContentsMargins(20, 20, 20, 20)
        layout_input.setSpacing(15)

        # Title
        title_box = QHBoxLayout()
        self.lbl_title_input = QLabel("Input Absensi Harian")
        title_box.addWidget(self.lbl_title_input)
        
        # Tanggal (Right aligned)
        self.lbl_tgl = QLabel("Tanggal:")
        self.tanggal = QDateEdit()
        self.tanggal.setDate(QDate.currentDate())
        self.tanggal.setCalendarPopup(True)
        self.tanggal.setDisplayFormat("dd MMMM yyyy")
        self.tanggal.setFixedWidth(150)
        
        title_box.addStretch()
        title_box.addWidget(self.lbl_tgl)
        title_box.addWidget(self.tanggal)
        
        layout_input.addLayout(title_box)

        # Table Input
        self.table_input = QTableWidget()
        self.table_input.setColumnCount(3)
        self.table_input.setHorizontalHeaderLabels(["No", "Nama Siswa", "Keterangan"])
        self.table_input.verticalHeader().setVisible(False)
        self.table_input.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed) # No
        self.table_input.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch) # Nama
        self.table_input.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed) # Keterangan
        
        self.table_input.setColumnWidth(0, 50)
        self.table_input.setColumnWidth(2, 200) # Wider Keterangan
        
        # Search Input
        h_search = QHBoxLayout()
        h_search.addStretch()
        
        # Filter Kelas Input
        self.combo_kelas = QComboBox()
        self.combo_kelas.addItem("Semua Kelas")
        self.combo_kelas.addItems(["1", "2", "3", "4", "5", "6"])
        self.combo_kelas.currentIndexChanged.connect(self.load_siswa) # Reload list on change
        self.lbl_filter_kelas = QLabel("Filter Kelas:")
        h_search.addWidget(self.lbl_filter_kelas)
        h_search.addWidget(self.combo_kelas)

        self.search_input_harian = QLineEdit()
        self.search_input_harian.setPlaceholderText("Cari Siswa...")
        self.search_input_harian.setFixedWidth(200)
        self.search_input_harian.textChanged.connect(self.search_input)
        h_search.addWidget(self.search_input_harian)
        
        # Refresh Button
        self.btn_refresh = QPushButton("Refresh Data")
        self.btn_refresh.setCursor(Qt.PointingHandCursor)
        self.btn_refresh.clicked.connect(self.load_siswa)
        self.btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                padding: 5px 10px;
                border-radius: 5px;
                border: none;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #7B1FA2; }
        """)
        h_search.addWidget(self.btn_refresh)
        
        layout_input.addLayout(h_search)

        layout_input.addWidget(self.table_input)

        # Button Simpan
        self.btn_simpan = QPushButton("Simpan Absensi")
        self.btn_simpan.setCursor(Qt.PointingHandCursor)
        self.btn_simpan.setMinimumHeight(40)
        self.btn_simpan.clicked.connect(self.simpan_absensi)
        layout_input.addWidget(self.btn_simpan)

        main_layout.addWidget(self.card_input)

        # === CARD 2: REKAP ABSENSI ===
        self.card_rekap = QWidget()
        layout_rekap = QVBoxLayout(self.card_rekap)
        layout_rekap.setContentsMargins(20, 20, 20, 20)

        # Header Rekap
        h_header_rekap = QHBoxLayout()
        self.lbl_title_rekap = QLabel("Rekap Absensi Siswa")
        h_header_rekap.addWidget(self.lbl_title_rekap)
        
        h_header_rekap.addStretch()

        # Search Rekap
        self.combo_kelas_rekap = QComboBox()
        self.combo_kelas_rekap.addItem("Semua Kelas")
        self.combo_kelas_rekap.addItems(["1", "2", "3", "4", "5", "6"])
        self.combo_kelas_rekap.currentIndexChanged.connect(self.load_rekap) # Reload pivot on change
        self.lbl_filter_rekap = QLabel("Filter Kelas:")
        h_header_rekap.addWidget(self.lbl_filter_rekap)
        h_header_rekap.addWidget(self.combo_kelas_rekap)

        self.search_input_rekap = QLineEdit()
        self.search_input_rekap.setPlaceholderText("Cari Siswa...")
        self.search_input_rekap.setFixedWidth(200)
        self.search_input_rekap.textChanged.connect(self.search_rekap)
        h_header_rekap.addWidget(self.search_input_rekap)
        
        layout_rekap.addLayout(h_header_rekap)

        # Table Rekap
        self.table_rekap = QTableWidget()
        # Columns will be set in load_rekap
        self.table_rekap.verticalHeader().setVisible(False) # Hide default row numbers
        layout_rekap.addWidget(self.table_rekap)
        
        main_layout.addWidget(self.card_rekap)

        self.load_siswa()
        self.load_rekap()
        
        # Apply Default Theme
        self.apply_theme("light")

    # Menerapkan Tema ke Halaman Absensi
    def apply_theme(self, mode):
        """Menerapkan tema light/dark."""
        self.current_theme = mode
        if mode == "dark":
            bg_color = "#2d2d2d"
            text_color = "#ffffff"
            input_bg = "#3e3e3e"
            border_color = "#555"
            header_bg = "#3e3e3e"
            title_color = "#ffffff"
            btn_bg = "#2196F3"
            btn_hover = "#1976D2"
        else:
            bg_color = "white"
            text_color = "#333"
            input_bg = "#fafafa"
            border_color = "#ccc"
            header_bg = "#f5f5f5"
            title_color = "#333"
            btn_bg = "#4CAF50" # Green for Simpan
            btn_hover = "#388E3C"
            
        style_card = f"""
            QWidget {{
                background-color: {bg_color};
                border-radius: 15px;
                color: {text_color};
            }}
            QDateEdit, QComboBox, QLineEdit {{
                border: 1px solid {border_color};
                padding: 8px;
                border-radius: 6px;
                background-color: {input_bg};
                color: {text_color};
            }}
            QTableWidget {{
                border: 1px solid {border_color};
                gridline-color: {border_color};
                color: {text_color};
                background-color: {bg_color};
            }}
            QHeaderView::section {{
                background-color: {header_bg};
                padding: 8px;
                border: 1px solid {border_color};
                font-weight: bold;
                color: {text_color};
            }}
        """
        self.card_input.setStyleSheet(style_card)
        self.card_rekap.setStyleSheet(style_card)
        
        # Titles
        title_style = f"font-size: 18px; font-weight:bold; color: {title_color}; margin-bottom: 5px;"
        if hasattr(self, 'lbl_title_input'): self.lbl_title_input.setStyleSheet(title_style)
        if hasattr(self, 'lbl_title_rekap'): self.lbl_title_rekap.setStyleSheet(title_style)
        
        # Labels
        label_style = f"color: {text_color};"
        if hasattr(self, 'lbl_tgl'): self.lbl_tgl.setStyleSheet(label_style)
        if hasattr(self, 'lbl_filter_kelas'): self.lbl_filter_kelas.setStyleSheet(label_style)
        if hasattr(self, 'lbl_filter_rekap'): self.lbl_filter_rekap.setStyleSheet(label_style)

        # Button Simpan
        self.btn_simpan.setStyleSheet(f"""
            QPushButton {{
                background-color: {btn_bg};
                color: white;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
                border: none;
            }}
            QPushButton:hover {{ background-color: {btn_hover}; }}
        """)

    # Mencari Siswa di Tabel Input Absensi
    def search_input(self):
        """Memfilter tabel input absensi berdasarkan nama siswa."""
        text = self.search_input_harian.text().lower()
        for row in range(self.table_input.rowCount()):
            item = self.table_input.item(row, 1) # Nama ada di kolom 1
            if item and text in item.text().lower():
                self.table_input.setRowHidden(row, False)
            else:
                self.table_input.setRowHidden(row, True)

    # Mencari Siswa di Tabel Rekap Absensi
    def search_rekap(self):
        """Memfilter tabel rekap absensi berdasarkan nama siswa."""
        text = self.search_input_rekap.text().lower()
        for row in range(self.table_rekap.rowCount()):
            item = self.table_rekap.item(row, 1) # Nama ada di kolom 1
            if item and text in item.text().lower():
                self.table_rekap.setRowHidden(row, False)
            else:
                self.table_rekap.setRowHidden(row, True)

    # Memuat Daftar Siswa ke Tabel Input Absensi
    def load_siswa(self):
        """Memuat daftar siswa ke tabel absensi (dengan filter kelas)."""
        kelas_filter = self.combo_kelas.currentText()
        
        conn = connect_db()
        cursor = conn.cursor()
        
        if kelas_filter == "Semua Kelas":
            cursor.execute("SELECT nama FROM siswa ORDER BY nama ASC")
        else:
            cursor.execute("SELECT nama FROM siswa WHERE kelas=? ORDER BY nama ASC", (kelas_filter,))
            
        data = cursor.fetchall()
        
        current_date = self.tanggal.date().toString("yyyy-MM-dd")
        cursor.execute("SELECT nama, keterangan FROM absensi WHERE tanggal=?", (current_date,))
        existing_data = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()

        self.table_input.setRowCount(len(data))
        for row, item in enumerate(data):
            nama_siswa = item[0]
            
            # Col 0: No
            no_item = QTableWidgetItem(str(row + 1))
            no_item.setTextAlignment(Qt.AlignCenter)
            no_item.setFlags(Qt.ItemIsEnabled)
            # Remove hardcoded color
            self.table_input.setItem(row, 0, no_item)

            # Col 1: Nama siswa
            nama_item = QTableWidgetItem(nama_siswa)
            nama_item.setFlags(Qt.ItemIsEnabled)
            # Remove hardcoded color
            self.table_input.setItem(row, 1, nama_item)

            # Col 2: ComboBox Absensi
            combo = NoScrollComboBox()
            combo.addItems(["Hadir", "Sakit", "Izin", "Alfa"])
            # Remove hardcoded color, apply_theme handles it
            
            # Set selected if exists
            if nama_siswa in existing_data:
                combo.setCurrentText(existing_data[nama_siswa])
            
            combo.currentTextChanged.connect(
                lambda _, r=row: self.set_warna(r)
            )
            self.table_input.setCellWidget(row, 2, combo)
            self.set_warna(row)

    # Mengatur Warna Indikator Keterangan Absen
    def set_warna(self, row):
        """Mengubah warna background combobox sesuai status kehadiran."""
        combo = self.table_input.cellWidget(row, 2)
        if not combo: return
        status = combo.currentText()

        warna = {
            "Hadir": "#E8F5E9", # Green
            "Sakit": "#FFFDE7", # Yellow
            "Izin": "#E3F2FD",  # Blue
            "Alfa": "#FFEBEE"   # Red
        }
        # In dark mode, these colors might be too bright.
        # Ideally, we'd adjust them, but for now we keep them or create a lighter/darker set.
        # But user just wanted "sesuai tema".
        # Let's keep these pastel colors as they are for status indicators.
        # But ensure text color is readable.
        combo.setStyleSheet(f"background-color:{warna.get(status, 'white')}; border: none; color: #333;")

    # Menyimpan Data Absensi Harian ke Database
    def simpan_absensi(self):
        """Menyimpan data absensi ke database."""
        tanggal = self.tanggal.date().toString("yyyy-MM-dd")
        conn = connect_db()
        cursor = conn.cursor()

        try:
            for row in range(self.table_input.rowCount()):
                nama = self.table_input.item(row, 1).text() # Name is now at col 1
                combo = self.table_input.cellWidget(row, 2) # Combo at col 2
                ket = combo.currentText()

                # Check existing
                cursor.execute("SELECT id FROM absensi WHERE nama=? AND tanggal=?", (nama, tanggal))
                exist = cursor.fetchone()
                
                if exist:
                    cursor.execute("UPDATE absensi SET keterangan=? WHERE id=?", (ket, exist[0]))
                else:
                    cursor.execute(
                        "INSERT INTO absensi (nama, tanggal, keterangan) VALUES (?, ?, ?)",
                        (nama, tanggal, ket)
                    )

            conn.commit()
            # Custom Success Notification
            success_msg = QMessageBox(self)
            success_msg.setWindowTitle("Sukses")
            success_msg.setText("Data Absensi Berhasil Disimpan!")
            success_msg.setIcon(QMessageBox.Information)
            # Standard apply_theme handles msgbox style if we use self.styleSheet?
            # Or we let it be. Apply_theme sets QMessageBox global style in this widget?
            # Let's use simple exec.
            success_msg.exec()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal menyimpan: {e}")
        finally:
            conn.close()
            self.load_rekap() # Refresh summary

    # Memuat Rekapitulasi Absensi ke Tabel
    def load_rekap(self):
        """Menampilkan rekap absensi dalam bentuk Pivot Table (Siswa x Tanggal)."""
        kelas_filter = self.combo_kelas_rekap.currentText()
        
        conn = connect_db()
        cursor = conn.cursor()
        
        # 1. Get All Students (Filtered)
        if kelas_filter == "Semua Kelas":
            cursor.execute("SELECT nama FROM siswa ORDER BY nama ASC")
        else:
            cursor.execute("SELECT nama FROM siswa WHERE kelas=? ORDER BY nama ASC", (kelas_filter,))
            
        students = [r[0] for r in cursor.fetchall()]
        
        # 2. Get Distinct Dates (Columns)
        cursor.execute("SELECT DISTINCT tanggal FROM absensi ORDER BY tanggal ASC")
        dates = [r[0] for r in cursor.fetchall()]
        
        # 3. Get All Data
        cursor.execute("SELECT nama, tanggal, keterangan FROM absensi")
        data = cursor.fetchall()
        conn.close()
        
        # Map: history[nama][tanggal] = keterangan
        history = {nama: {} for nama in students}
        for nama, tgl, ket in data:
            if nama in history:
                history[nama][tgl] = ket
        
        # 4. Setup Table
        # Columns: No + Nama Siswa + [Date 1, Date 2, ...]
        headers = ["No", "Nama Siswa"] + dates
        self.table_rekap.setColumnCount(len(headers))
        self.table_rekap.setHorizontalHeaderLabels(headers)
        self.table_rekap.setRowCount(len(students))
        self.table_rekap.setColumnWidth(0, 50) # No column width
        self.table_rekap.setColumnWidth(1, 200) # Wider Name Column
        
        # 5. Populate
        row_colors = {
            "Hadir": "#E8F5E9", # Green
            "Sakit": "#FFFDE7", # Yellow
            "Izin": "#E3F2FD",  # Blue
            "Alfa": "#FFEBEE"   # Red
        }
        
        for row_idx, nama in enumerate(students):
            # Col 0: No
            item_no = QTableWidgetItem(str(row_idx + 1))
            item_no.setTextAlignment(Qt.AlignCenter)
            # Remove hardcoded color
            self.table_rekap.setItem(row_idx, 0, item_no)

            # Col 1: Name Name
            item_name = QTableWidgetItem(nama)
            item_name.setFlags(Qt.ItemIsEnabled)
            # Remove hardcoded color
            self.table_rekap.setItem(row_idx, 1, item_name)
            
            # Date Columns (start at col 2)
            for col_idx, tgl in enumerate(dates, 2): 
                status = history[nama].get(tgl, "-")
                
                item_val = QTableWidgetItem(status)
                item_val.setTextAlignment(Qt.AlignCenter)
                # Remove hardcoded color
                
                # Colorize cell background
                if status in row_colors:
                    item_val.setBackground(QColor(row_colors[status]))
                    # For colored cells, ensure text is readable. 
                    # Default black text is fine for these pastel colors.
                    item_val.setForeground(QColor("#333")) 
                
                # Make read only
                item_val.setFlags(Qt.ItemIsEnabled)
                
                self.table_rekap.setItem(row_idx, col_idx, item_val)


