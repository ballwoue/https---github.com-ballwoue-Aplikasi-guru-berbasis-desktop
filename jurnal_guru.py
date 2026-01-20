from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QTextEdit, QPushButton, QTableWidget, QTableWidgetItem, 
    QHeaderView, QDateEdit, QComboBox, QMessageBox
)
from PySide6.QtCore import Qt, QDate
from database import connect_db

class JurnalGuru(QWidget):
    # Inisialisasi Halaman Jurnal Guru
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(20)
        self.layout.setContentsMargins(20, 20, 20, 20)

        # Title
        self.lbl_title = QLabel("Jurnal Mengajar Guru")
        # Style set in apply_theme
        self.layout.addWidget(self.lbl_title)

        # === CARD INPUT ===
        self.card_input = QWidget()
        
        self.apply_theme("light")
        # apply_theme moved to end
        
        
        layout_input = QVBoxLayout(self.card_input) # Restore broken layout definition
        
        # Form Rows

        # Row 1: Tanggal & Kelas
        row1 = QHBoxLayout()
        
        # Tanggal
        row1.addWidget(QLabel("Tanggal:"))
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setDisplayFormat("dd MMMM yyyy")
        row1.addWidget(self.date_edit)
        
        # Kelas
        row1.addWidget(QLabel("Kelas:"))
        self.combo_kelas = QComboBox()
        self.combo_kelas.addItems(["1", "2", "3", "4", "5", "6"])
        row1.addWidget(self.combo_kelas)
        
        layout_input.addLayout(row1)

        # Row 2: Mapel
        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Mata Pelajaran:"))
        self.combo_mapel = QComboBox()
        self.combo_mapel.addItems([
            "Bahasa Indonesia", "Bahasa Inggris", "PJOK", 
            "Matematika", "Pendidikan Pancasila", "IPAS", "Agama", "Seni Budaya"
        ])
        row2.addWidget(self.combo_mapel)
        layout_input.addLayout(row2)

        # Row 3: Materi
        layout_input.addWidget(QLabel("Materi yang diajarkan:"))
        self.input_materi = QTextEdit()
        self.input_materi.setPlaceholderText("Tuliskan ringkasan materi...")
        self.input_materi.setFixedHeight(60)
        layout_input.addWidget(self.input_materi)

        # Row 4: Halaman
        h_hal = QHBoxLayout()
        h_hal.addWidget(QLabel("Sampai Halaman Berapa:"))
        self.input_halaman = QLineEdit()
        self.input_halaman.setPlaceholderText("Contoh: Hal 30-35")
        h_hal.addWidget(self.input_halaman)
        layout_input.addLayout(h_hal)

        # Button Simpan
        btn_simpan = QPushButton("Simpan Jurnal")
        btn_simpan.setCursor(Qt.PointingHandCursor)
        btn_simpan.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover { background-color: #1976D2; }
        """)
        btn_simpan.clicked.connect(self.simpan_jurnal)
        layout_input.addWidget(btn_simpan)

        self.layout.addWidget(self.card_input)

        # === TABLE HISTORY ===
        self.lbl_hist = QLabel("Riwayat Jurnal Mengajar")
        self.lbl_hist.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 10px;")
        self.layout.addWidget(self.lbl_hist)

        self.table = QTableWidget()
        self.table.setColumnCount(7) # Added No Column
        self.table.setHorizontalHeaderLabels(["ID", "No", "Tanggal", "Kelas", "Mapel", "Materi", "Halaman"])
        self.table.hideColumn(0) # Hide ID
        self.table.verticalHeader().setVisible(False) # Hide default numbers
        self.table.setShowGrid(True) # Show grid lines
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Stretch) # Stretch Materi
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed) # Fixed No
        self.table.setColumnWidth(1, 50)
        
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #2d2d2d;
                border: 1px solid #444;
                color: #ffffff;
                gridline-color: #888;
            }
            QHeaderView::section {
                background-color: #3e3e3e;
                padding: 5px;
                border: 1px solid #444;
                color: #ffffff;
            }
            QTableWidget::item {
                border-bottom: 1px solid #444;
            }
        """)
        self.layout.addWidget(self.table)

        # Button Hapus
        btn_hapus = QPushButton("Hapus Jurnal Terpilih")
        btn_hapus.setStyleSheet("background-color: #FFEBEE; color: #D32F2F; border: 1px solid #FFCDD2; padding: 8px; border-radius: 4px;")
        btn_hapus.clicked.connect(self.hapus_jurnal)
        self.layout.addWidget(btn_hapus)

        self.load_data()
        
        self.load_data()
        
        # Apply Theme (Safe to call now)
        self.apply_theme("light")

    # Menerapkan Tema ke Halaman Jurnal
    def apply_theme(self, mode):
        """Menerapkan tema light/dark."""
        if mode == "dark":
            bg_color = "#2d2d2d"
            text_color = "#ffffff"
            input_bg = "#3e3e3e"
            border_color = "#555"
            header_bg = "#3e3e3e"
            title_color = "#ffffff"
        else:
            bg_color = "white"
            text_color = "#333"
            input_bg = "#FAFAFA"
            border_color = "#CCC"
            header_bg = "#F0F0F0"
            title_color = "#333"
            
        style = f"""
            QWidget {{
                background-color: {bg_color};
                border-radius: 10px;
                color: {text_color};
            }}
            QLineEdit, QComboBox, QDateEdit, QTextEdit {{
                border: 1px solid {border_color};
                padding: 8px;
                border-radius: 5px;
                background-color: {input_bg};
                color: {text_color};
            }}
            QTableWidget {{
                background-color: {bg_color};
                border: 1px solid {border_color};
                color: {text_color};
                gridline-color: #888;
            }}
            QHeaderView::section {{
                background-color: {header_bg};
                padding: 5px;
                border: 1px solid {border_color};
                color: {text_color};
            }}
            QTableWidget::item {{
                border-bottom: 1px solid {border_color};
            }}
        """
        self.card_input.setStyleSheet(style)
        if hasattr(self, 'table'):
            self.table.setStyleSheet(style)
        
        if hasattr(self, 'lbl_title'):
            self.lbl_title.setStyleSheet(f"font-size: 20px; font-weight: bold; color: {title_color};")

        if hasattr(self, 'lbl_hist'):
            self.lbl_hist.setStyleSheet(f"font-size: 16px; font-weight: bold; margin-top: 10px; color: {title_color};")

    # Menyimpan Data Jurnal ke Database
    def simpan_jurnal(self):
        tanggal = self.date_edit.date().toString("yyyy-MM-dd")
        kelas = self.combo_kelas.currentText()
        mapel = self.combo_mapel.currentText()
        materi = self.input_materi.toPlainText().strip()
        halaman = self.input_halaman.text().strip()

        if not materi or not halaman:
            QMessageBox.warning(self, "Peringatan", "Materi dan Halaman wajib diisi!")
            return

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO jurnal_guru (tanggal, kelas, mapel, materi, halaman)
            VALUES (?, ?, ?, ?, ?)
        """, (tanggal, kelas, mapel, materi, halaman))
        conn.commit()
        conn.close()

        QMessageBox.information(self, "Sukses", "Jurnal berhasil disimpan!")
        self.input_materi.clear()
        self.input_halaman.clear()
        self.load_data()

    # Memuat Riwayat Jurnal
    def load_data(self):
        self.table.setRowCount(0)
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM jurnal_guru ORDER BY id DESC") # Newest first
        rows = cursor.fetchall()
        conn.close()

        for i, row_data in enumerate(rows):
            row_idx = self.table.rowCount()
            self.table.insertRow(row_idx)
            
            # ID (Hidden)
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(row_data[0])))
            
            # No
            item_no = QTableWidgetItem(str(i + 1))
            item_no.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 1, item_no)
            
            # Data Columns: Tanggal, Kelas, Mapel, Materi, Halaman
            # row_data: (id, tanggal, kelas, mapel, materi, halaman)
            # Map Indices: 1->Tanggal, 2->Kelas, 3->Mapel, 4->Materi, 5->Halaman
            
            # Tanggal (Center)
            item_tgl = QTableWidgetItem(str(row_data[1]))
            item_tgl.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 2, item_tgl)
            
            # Kelas (Center)
            item_kls = QTableWidgetItem(str(row_data[2]))
            item_kls.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 3, item_kls)
            
            # Mapel (Center)
            item_mapel = QTableWidgetItem(str(row_data[3]))
            item_mapel.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 4, item_mapel)
            
            # Materi (Left - Default)
            item_materi = QTableWidgetItem(str(row_data[4]))
            self.table.setItem(row_idx, 5, item_materi)
            
            # Halaman (Center)
            item_hal = QTableWidgetItem(str(row_data[5]))
            item_hal.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 6, item_hal)

    # Menghapus Data Jurnal Terpilih
    def hapus_jurnal(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Peringatan", "Pilih data yang akan dihapus!")
            return
        
        id_jurnal = self.table.item(current_row, 0).text()
        confirm = QMessageBox.question(self, "Konfirmasi", "Yakin ingin menghapus jurnal ini?", QMessageBox.Yes | QMessageBox.No)
        
        if confirm == QMessageBox.Yes:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM jurnal_guru WHERE id=?", (id_jurnal,))
            conn.commit()
            conn.close()
            self.load_data()
            QMessageBox.information(self, "Sukses", "Data berhasil dihapus.")
