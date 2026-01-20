from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QGridLayout, QTableWidget,
    QTableWidgetItem, QMessageBox, QComboBox, QDateEdit,
    QHeaderView
)
from PySide6.QtCore import Qt, QDate
from database import connect_db


class DataSiswa(QWidget):
    # Inisialisasi Halaman Data Siswa
    def __init__(self):
        """Inisialisasi halaman data siswa, setup UI, dan load data."""
        super().__init__()
        self.id_terpilih = None

        # Main Layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0,0,0,0)

        # Card Container
        self.frame = QWidget()
        card_layout = QVBoxLayout(self.frame)
        
        # Apply default theme
        self.current_theme = "light" # Default will be overridden by dashboard
        # self.apply_theme("light") -> Moved to end of __init__
        
        
        # Styles will be applied at the end

        card_layout.setContentsMargins(20, 20, 20, 20)
        
        main_layout.addWidget(self.frame)

        self.title = QLabel("Data Siswa")
        # Style handles by apply_theme
        card_layout.addWidget(self.title)

        # ===== FORM INPUT =====
        form_layout = QGridLayout()

        self.nama = QLineEdit()
        self.nama.setPlaceholderText("Nama Siswa")
        
        self.jk = QComboBox()
        self.jk.addItems(["Laki-laki", "Perempuan"])

        self.nis = QLineEdit()
        self.nis.setPlaceholderText("NIS")

        self.tempat_lahir = QLineEdit()
        self.tempat_lahir.setPlaceholderText("Tempat Lahir")

        self.tanggal_lahir = QDateEdit()
        self.tanggal_lahir.setCalendarPopup(True)
        self.tanggal_lahir.setDisplayFormat("yyyy-MM-dd")
        self.tanggal_lahir.setDate(QDate.currentDate())

        self.alamat = QLineEdit()
        self.alamat.setPlaceholderText("Alamat")

        self.kelas = QComboBox()
        self.kelas.addItems(["1", "2", "3", "4", "5", "6"])

        # Row 0
        form_layout.addWidget(QLabel("Nama:"), 0, 0)
        form_layout.addWidget(self.nama, 0, 1)
        form_layout.addWidget(QLabel("Jenis Kelamin:"), 0, 2)
        form_layout.addWidget(self.jk, 0, 3)

        # Row 1
        form_layout.addWidget(QLabel("NIS:"), 1, 0)
        form_layout.addWidget(self.nis, 1, 1)
        form_layout.addWidget(QLabel("Tempat Lahir:"), 1, 2)
        form_layout.addWidget(self.tempat_lahir, 1, 3)
        
        # Row 2
        form_layout.addWidget(QLabel("Tanggal Lahir:"), 2, 0)
        form_layout.addWidget(self.tanggal_lahir, 2, 1)
        form_layout.addWidget(QLabel("Alamat:"), 2, 2)
        form_layout.addWidget(self.alamat, 2, 3)

        # Row 3 (New)
        form_layout.addWidget(QLabel("Kelas:"), 3, 0)
        form_layout.addWidget(self.kelas, 3, 1)

        btn_container = QHBoxLayout()
        btn_simpan = QPushButton("Simpan")
        btn_edit = QPushButton("Edit")
        btn_hapus = QPushButton("Hapus")
        
        # Button Styling
        for btn in [btn_simpan, btn_edit, btn_hapus]:
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    color: white;
                    padding: 6px 15px;
                    border-radius: 5px;
                    border: none;
                    font-weight: bold;
                }
                QPushButton:hover { background-color: #1976D2; }
            """)
        btn_hapus.setStyleSheet(btn_hapus.styleSheet().replace("#2196F3", "#F44336").replace("#1976D2", "#D32F2F"))

        btn_simpan.clicked.connect(self.simpan)
        btn_edit.clicked.connect(self.edit)
        btn_hapus.clicked.connect(self.hapus)

        btn_container.addWidget(btn_simpan)
        btn_container.addWidget(btn_edit)
        btn_container.addWidget(btn_hapus)
        btn_container.addStretch()

        card_layout.addLayout(form_layout)
        card_layout.addLayout(btn_container)

        # ===== SEARCH INPUT & FILTER =====
        h_search = QHBoxLayout()
        h_search.addStretch()
        
        self.combo_filter_kelas = QComboBox()
        self.combo_filter_kelas.addItem("Semua Kelas")
        self.combo_filter_kelas.addItems(["1", "2", "3", "4", "5", "6"])
        self.combo_filter_kelas.currentIndexChanged.connect(self.search_data)
        h_search.addWidget(QLabel("Filter Kelas:"))
        h_search.addWidget(self.combo_filter_kelas)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Cari Siswa...")
        self.search_input.setFixedWidth(200)
        # Style handles by apply_theme
        self.search_input.textChanged.connect(self.search_data)
        h_search.addWidget(self.search_input)
        card_layout.addLayout(h_search)

        # ===== TABEL =====
        self.table = QTableWidget()
        self.table.setColumnCount(9) # +1 for No
        self.table.setHorizontalHeaderLabels(
            ["No", "ID", "Nama Lengkap", "Jenis Kelamin", "NIS", "Tempat Lahir", "Tanggal Lahir", "Alamat", "Kelas"]
        )
        self.table.setColumnHidden(1, True) # Hide ID
        self.table.verticalHeader().setVisible(False) # Hide default numbers
        self.table.setShowGrid(True) # Show grid lines
        
        # Resize No Column
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 50)
        
        # Column Resizing Logic
        # 2: Nama Lengkap -> Stretch
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        
        # 3: JK -> Fixed
        self.table.setColumnWidth(3, 100)
        
        # 4: NIS -> Fixed
        self.table.setColumnWidth(4, 80)
        
        # 5: Tempat Lahir -> Stretch
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Stretch)
        
        # 6: Tanggal Lahir -> Fixed
        self.table.setColumnWidth(6, 100)
        
        # 7: Alamat -> Stretch
        self.table.horizontalHeader().setSectionResizeMode(7, QHeaderView.Stretch)
        
        # 8: Kelas -> Fixed & Smaller
        self.table.horizontalHeader().setSectionResizeMode(8, QHeaderView.Fixed)
        self.table.setColumnWidth(8, 50)
        
        self.table.cellClicked.connect(self.pilih_data)
        # self.table.horizontalHeader().setStretchLastSection(True) # Removed to prevent conflict with custom stretch

        card_layout.addWidget(self.table)
        
        
        # Load initial data
        self.load_data()
        
        # Apply default theme (must be called after UI is built)
        self.apply_theme("light")

    def search_data(self):
        """Memfilter baris di tabel berdasarkan nama siswa dan kelas."""
        text = self.search_input.text().lower()
        filter_kelas = self.combo_filter_kelas.currentText()
        
        for row in range(self.table.rowCount()):
            item_nama = self.table.item(row, 2)
            item_kelas = self.table.item(row, 8)
            
            match_text = True
            if text and item_nama:
                if text not in item_nama.text().lower():
                    match_text = False
            
            match_kelas = True
            if filter_kelas != "Semua Kelas" and item_kelas:
                if item_kelas.text() != filter_kelas:
                    match_kelas = False
            
            if match_text and match_kelas:
                self.table.setRowHidden(row, False)
            else:
                self.table.setRowHidden(row, True)

    # Memuat Data Siswa dari Database
    def load_data(self):
        """
        Memuat data siswa dari database ke tabel.
        Mengambil kolom: id, nama, jk, nis, tempat_lahir, tanggal_lahir, alamat, kelas.
        """
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, nama, jk, nis, tempat_lahir, tanggal_lahir, alamat, kelas FROM siswa ORDER BY nama ASC"
        )
        data = cursor.fetchall()
        conn.close()

        self.table.setRowCount(len(data))
        for row, item in enumerate(data):
            no_item = QTableWidgetItem(str(row + 1))
            no_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 0, no_item) # Numbering
            self.table.setItem(row, 1, QTableWidgetItem(str(item[0]))) # ID
            self.table.setItem(row, 2, QTableWidgetItem(item[1])) # Nama
            
            jk_item = QTableWidgetItem(item[2])
            jk_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 3, jk_item) # JK
            
            nis_item = QTableWidgetItem(item[3] if item[3] else "")
            nis_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 4, nis_item) # NIS
            
            self.table.setItem(row, 5, QTableWidgetItem(item[4] if item[4] else "")) # Tempat Lahir
            
            tgl_item = QTableWidgetItem(item[5] if item[5] else "")
            tgl_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 6, tgl_item) # Tanggal Lahir
            
            self.table.setItem(row, 7, QTableWidgetItem(item[6] if item[6] else "")) # Alamat

            kelas_item = QTableWidgetItem(item[7] if item[7] else "")
            kelas_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 8, kelas_item) # Kelas

    # Menyimpan Data Siswa Baru
    def simpan(self):
        """
        Menyimpan data siswa baru ke database.
        Validasi nama wajib diisi.
        """
        nama = self.nama.text().strip()
        jk = self.jk.currentText()
        nis = self.nis.text().strip()
        tempat = self.tempat_lahir.text().strip()
        tanggal = self.tanggal_lahir.date().toString("yyyy-MM-dd")
        alamat = self.alamat.text().strip()
        kelas = self.kelas.currentText()

        if not nama:
            QMessageBox.warning(
                self, "Peringatan", "Nama siswa wajib diisi!"
            )
            return

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO siswa (nama, jk, nis, tempat_lahir, tanggal_lahir, alamat, kelas) 
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (nama, jk, nis, tempat, tanggal, alamat, kelas)
        )
        conn.commit()
        conn.close()

        # Success Notification
        # Success Notification
        # Success Notification (Use standard style)
        QMessageBox.information(self, "Sukses", "Data siswa berhasil disimpan!")
        
        self.clear_inputs()
        self.load_data()

    # Memilih Data Siswa dari Tabel untuk Diedit
    def pilih_data(self, row):
        """
        Memilih data dari tabel untuk mengisi form input.
        Mengambil data langsung dari database untuk akurasi.
        """
        id_siswa = self.table.item(row, 1).text()
        self.id_terpilih = id_siswa
        
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM siswa WHERE id = ?", (id_siswa,))
        data = cursor.fetchone()
        conn.close()
        
        if data:
            # data indices depend on table structure in DB, typically:
            # id, nama, jk, nis, tempat_lahir, tanggal_lahir, alamat, kelas
            # adjust based on DB schema. Assuming standard schema order:
            # 0: id, 1: nama, 2: jk, 3: nis, 4: tempat_lahir, 5: tanggal_lahir, 6: alamat, 7: kelas
            
            self.nama.setText(data[1])
            self.jk.setCurrentText(data[2])
            self.nis.setText(data[3] if data[3] else "")
            self.tempat_lahir.setText(data[4] if data[4] else "")
            
            tgl_str = data[5]
            if tgl_str:
                 self.tanggal_lahir.setDate(QDate.fromString(tgl_str, "yyyy-MM-dd"))
            else:
                 self.tanggal_lahir.setDate(QDate.currentDate())
                 
            self.alamat.setText(data[6] if data[6] else "")
            
            kelas_val = data[7] if data[7] else "1"
            self.kelas.setCurrentText(kelas_val)

    # Mengupdate Data Siswa Terpilih
    def edit(self):
        """
        Mengupdate data siswa yang dipilih di database.
        Memerlukan id_terpilih yang diset via pilih_data.
        """
        if not self.id_terpilih:
            QMessageBox.warning(
                self, "Peringatan", "Pilih data dulu!"
            )
            return

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE siswa SET 
               nama=?, jk=?, nis=?, tempat_lahir=?, tanggal_lahir=?, alamat=?, kelas=? 
               WHERE id=?""",
            (
                self.nama.text(),
                self.jk.currentText(),
                self.nis.text(),
                self.tempat_lahir.text(),
                self.tanggal_lahir.date().toString("yyyy-MM-dd"),
                self.alamat.text(),
                self.kelas.currentText(),
                self.id_terpilih
            )
        )
        conn.commit()
        conn.close()

        # Success Notification
        QMessageBox.information(self, "Sukses", "Data siswa berhasil diperbarui!")

        self.clear_inputs()
        self.id_terpilih = None
        self.load_data()

    # Menghapus Data Siswa Terpilih
    def hapus(self):
        """
        Menghapus data siswa yang dipilih dari database.
        Menampilkan dialog konfirmasi sebelum menghapus.
        """
        if not self.id_terpilih:
            QMessageBox.warning(
                self, "Peringatan", "Pilih data dulu!"
            )
            return

        # Custom Styled Confirmation Dialog
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Konfirmasi Hapus")
        msg_box.setText("Apakah Anda yakin ingin menghapus data ini?")
        msg_box.setIcon(QMessageBox.Question)
        msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)

        # Determine colors based on current theme to ensure text visibility
        current_theme = getattr(self, "current_theme", "light")
        if current_theme == "dark":
            bg_color = "#2d2d2d"
            text_color = "#ffffff"
        else:
            bg_color = "#ffffff"
            text_color = "#333333" # Dark gray for readability in light mode

        msg_box.setStyleSheet(f"""
            QMessageBox {{
                background-color: {bg_color};
            }}
            QLabel {{
                color: {text_color};
                font-size: 13px;
            }}
            QPushButton {{
                background-color: #2196F3;
                color: white;
                padding: 6px 15px;
                border-radius: 4px;
                font-weight: bold;
                min-width: 60px;
            }}
            QPushButton:hover {{
                background-color: #1976D2;
            }}
        """)
        
        # Check if user clicked Yes
        if msg_box.exec() == QMessageBox.Yes:

            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM siswa WHERE id=?",
                (self.id_terpilih,)
            )
            conn.commit()
            conn.close()

            # Success Notification
            QMessageBox.information(self, "Sukses", "Data siswa berhasil dihapus!")

            self.clear_inputs()
            self.id_terpilih = None
            self.load_data()

    # Membersihkan Field Input
    def clear_inputs(self):
        """Membersihkan semua field input form dan mereset tanggal."""
        self.nama.clear()
        self.nis.clear()
        self.tempat_lahir.clear()
        self.tanggal_lahir.setDate(QDate.currentDate())
        self.alamat.clear()
        self.kelas.setCurrentIndex(0)

    # Menerapkan Tema ke Halaman Siswa
    def apply_theme(self, mode):
        """Menerapkan tema (light/dark) pada halaman ini."""
        self.current_theme = mode
        if mode == "dark":
            # DARK THEME
            bg_color = "#2d2d2d" 
            text_color = "#ffffff"
            input_bg = "#3e3e3e"
            border_color = "#555"
            header_bg = "#3e3e3e"
            header_text = "#ffffff"
        else:
            # LIGHT THEME
            bg_color = "white"
            text_color = "#333"
            input_bg = "white" 
            border_color = "#CCC"
            header_bg = "#F0F0F0"
            header_text = "#333"
            
        # Stylesheet
        self.frame.setStyleSheet(f"""
            QWidget {{
                background-color: {bg_color};
                border-radius: 10px;
                color: {text_color};
            }}
            QLineEdit, QComboBox, QDateEdit {{
                border: 1px solid {border_color};
                padding: 5px;
                border-radius: 5px;
                color: {text_color};
                background-color: {input_bg};
            }}
            QTableWidget {{
                border: 1px solid {border_color};
                gridline-color: #888;
                color: {text_color};
                background-color: {bg_color};
            }}
            QHeaderView::section {{
                background-color: {header_bg};
                padding: 4px;
                border: 1px solid {border_color};
                color: {header_text};
            }}
            QLabel {{ color: {text_color}; }}
            QMessageBox {{ background-color: {bg_color}; }} 
        """)
        
        if hasattr(self, 'title'):
            self.title.setStyleSheet(f"font-size:20px;font-weight:bold; color: {text_color}; border:none;")

