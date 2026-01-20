from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem,
    QComboBox, QPushButton, QMessageBox, QLineEdit, QSpinBox, QHeaderView, QFileDialog
)
from PySide6.QtCore import Qt
import pandas as pd
from database import connect_db
import sqlite3
import sqlite3

class NilaiSiswa(QWidget):
    # Inisialisasi Halaman Data Nilai Siswa
    def __init__(self):
        """Inisialisasi halaman input nilai siswa."""
        super().__init__()
        self.id_terpilih = None

        # Main Layout
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # === CARD 1: INPUT NILAI ===
        self.card_input = QWidget()
        
        # Apply default theme
        self.current_theme = "light"
        # apply_theme moved to end
        
        
        # Define layout for card_input

        # Header Title
        self.lbl_title = QLabel("Input Nilai")
        # Style via apply_theme
        layout_input = QVBoxLayout(self.card_input)
        layout_input.setContentsMargins(20, 20, 20, 20)
        layout_input.setSpacing(10) # Reduced spacing
        layout_input.addWidget(self.lbl_title)

        # Row 1: Siswa & Mapel
        row1 = QHBoxLayout()
        row1.setSpacing(15)
        
        # Siswa
        v_siswa = QVBoxLayout()
        v_siswa.setSpacing(5)
        v_siswa.addWidget(QLabel("Pilih Siswa"))
        
        # Filter Kelas for Combo Siswa
        self.combo_kelas_input = QComboBox()
        self.combo_kelas_input.addItem("Semua Kelas")
        self.combo_kelas_input.addItems(["1", "2", "3", "4", "5", "6"])
        self.combo_kelas_input.currentIndexChanged.connect(self.load_siswa)
        v_siswa.addWidget(self.combo_kelas_input)

        self.combo_nama = QComboBox()
        self.combo_nama.setPlaceholderText("Pilih Siswa")
        self.combo_nama.setMinimumHeight(40)
        v_siswa.addWidget(self.combo_nama)
        row1.addLayout(v_siswa, 1)

        # Mapel
        v_mapel = QVBoxLayout()
        v_mapel.setSpacing(5)
        v_mapel.addWidget(QLabel("Mata Pelajaran"))
        self.input_mapel = QComboBox()
        self.input_mapel.addItems([
            "-- Pilih Mata Pelajaran --",
            "Bahasa Indonesia", "Bahasa Inggris", "PJOK", 
            "Matematika", "Pendidikan Pancasila", "IPAS", "Agama", "Seni Budaya"
        ])
        self.input_mapel.setMinimumHeight(40)
        v_mapel.addWidget(self.input_mapel)
        row1.addLayout(v_mapel, 1)
        
        layout_input.addLayout(row1)

        # Row 2: Grades Input
        row2 = QHBoxLayout()
        row2.setSpacing(10) # Reduced spacing

        # Helper for inputs
        # Membuat Input untuk Nilai
        def create_input(label, read_only=False):
            v = QVBoxLayout()
            v.setSpacing(5)
            lbl = QLabel(label)
            lbl = QLabel(label)
            lbl.setStyleSheet("font-size: 12px; font-weight: bold;") # Color handled by parent
            v.addWidget(lbl)
            
            if read_only:
                inp = QLineEdit()
                inp.setReadOnly(True)
                inp.setReadOnly(True)
                inp.setPlaceholderText("0")
                # Style handled by QLineEdit:read-only in apply_theme
            else:
                inp = QSpinBox()
                inp.setRange(0, 100)
                inp.setButtonSymbols(QSpinBox.NoButtons)
                inp.setAlignment(Qt.AlignCenter)
                inp.valueChanged.connect(self.hitung_otomatis)
            
            inp.setMinimumHeight(40)
            v.addWidget(inp)
            return v, inp

        # Harian 1
        l1, self.input_h1 = create_input("Nilai Harian 1")
        row2.addLayout(l1)
        
        # Others... (implied context, but I need to be precise or use multi_replace)
        # Actually I can just target the end of init if I knew where it was.
        # But wait, I need to REMOVE the early call too.
        # So I will use multi_replace.


        # Harian 2
        l2, self.input_h2 = create_input("Nilai Harian 2")
        row2.addLayout(l2)

        # Harian 3
        l3, self.input_h3 = create_input("Nilai Harian 3")
        row2.addLayout(l3)

        # MID (UTS)
        l_mid, self.input_uts = create_input("Nilai MID")
        # Removed inconsistent style override to match other inputs
        row2.addLayout(l_mid)

        # PAS (UAS)
        l_pas, self.input_uas = create_input("Nilai PAS")
        row2.addLayout(l_pas)

        # Raport
        l_raport, self.input_raport = create_input("Nilai Raport", read_only=True)
        self.input_raport.setMaximumWidth(150)
        row2.addLayout(l_raport)

        layout_input.addLayout(row2)

        # Button Simpan
        btn_layout = QHBoxLayout() # Wrapper for alignment
        btn_simpan = QPushButton("Simpan Nilai")
        btn_simpan.setCursor(Qt.PointingHandCursor)
        btn_simpan.setMinimumHeight(40)
        btn_simpan.setFixedWidth(180)
        btn_simpan.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: white;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
                border: none;
            }
            QPushButton:hover { background-color: #1D4ED8; }
            QPushButton:pressed { background-color: #1E40AF; }
        """)
        btn_simpan.clicked.connect(self.simpan_nilai)
        btn_layout.addWidget(btn_simpan)
        btn_layout.addStretch() # Align Left
        
        layout_input.addLayout(btn_layout)

        main_layout.addWidget(self.card_input)

        # === CARD 2: REKAP NILAI (PIVOT TABLE) ===
        self.card_table = QWidget()
        self.card_table.setStyleSheet("""
            QWidget {
                background-color: white;
                border-radius: 15px;
            }
            QTableWidget {
                border: 1px solid #444;
                gridline-color: #444;
                color: #ffffff;
                font-size: 13px;
            }
            QHeaderView::section {
                background-color: #3e3e3e;
                padding: 12px;
                border-bottom: 2px solid #444;
                font-weight: bold;
                color: #ffffff;
            }
            QTableWidget::item { # Padding cell
                padding: 5px;
            }
        """)
        layout_table = QVBoxLayout(self.card_table)
        layout_table.setContentsMargins(30, 30, 30, 30)

        # Header Table
        t_header = QHBoxLayout()
        lbl_rekap = QLabel("Rekap Nilai Siswa")
        lbl_rekap.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffffff;")
        t_header.addWidget(lbl_rekap)
        t_header.addStretch()

        # Tombol Edit & Hapus
        self.btn_edit_rekap = QPushButton("Edit")
        self.btn_hapus_rekap = QPushButton("Hapus")
        
        for btn in [self.btn_edit_rekap, self.btn_hapus_rekap]:
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedSize(80, 36) # Smaller size
            btn.setStyleSheet("""
                QPushButton { background-color: #2196F3; color: white; border-radius: 4px; font-weight: bold; border: none; }
                QPushButton:hover { background-color: #1976D2; }
            """)
        
        self.btn_hapus_rekap.setStyleSheet(self.btn_hapus_rekap.styleSheet().replace("#2196F3", "#F44336").replace("#1976D2", "#D32F2F"))
        
        self.btn_edit_rekap.clicked.connect(self.edit_nilai)
        self.btn_hapus_rekap.clicked.connect(self.hapus_nilai)

        t_header.addWidget(self.btn_edit_rekap)
        t_header.addWidget(self.btn_hapus_rekap)
        
        # Tombol Export Excel
        self.btn_export = QPushButton("Export Excel")
        self.btn_export.setCursor(Qt.PointingHandCursor)
        self.btn_export.setFixedSize(100, 36)
        self.btn_export.setStyleSheet("""
            QPushButton { background-color: #4CAF50; color: white; border-radius: 4px; font-weight: bold; border: none; }
            QPushButton:hover { background-color: #45a049; }
        """)
        self.btn_export.clicked.connect(self.export_excel)
        t_header.addWidget(self.btn_export)

        t_header.addSpacing(10)

        # Filter Kelas Rekap
        self.combo_kelas_rekap = QComboBox()
        self.combo_kelas_rekap.addItem("Semua Kelas")
        self.combo_kelas_rekap.addItems(["1", "2", "3", "4", "5", "6"])
        self.combo_kelas_rekap.currentIndexChanged.connect(self.load_nilai)
        t_header.addWidget(QLabel("Filter Kelas:"))
        t_header.addWidget(self.combo_kelas_rekap)

        # Search
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Cari Siswa...")
        self.search_input.setFixedWidth(200)
        # Style handles by apply_theme
        self.search_input.textChanged.connect(self.search_nilai)
        t_header.addWidget(self.search_input)
        
        layout_table.addLayout(t_header)

        # Table
        self.table = QTableWidget()
        # Columns mapped to known subjects
        self.subject_map = {
            "Agama": "Agama",
            "Pendidikan Pancasila": "PKn",
            "Bahasa Indonesia": "BI",
            "Matematika": "MTK",
            "IPAS": "IPAS",
            "Seni Budaya": "Seni",
            "PJOK": "PJOK",
            "Bahasa Inggris": "ING"
        }
        columns = ["No", "Nama Siswa"] + list(self.subject_map.values())
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True) # Enable Grid

        # Column Styling
        # 0: No
        self.table.setColumnWidth(0, 40)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        
        # 1: Nama (Wide)
        self.table.setColumnWidth(1, 250)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        
        # Others: Stretch / Equal
        for i in range(2, len(columns)):
            self.table.horizontalHeader().setSectionResizeMode(i, QHeaderView.Stretch)
            
        self.table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #444;
                gridline-color: #555;
                color: #ffffff;
                font-size: 13px;
                background-color: #2d2d2d;
            }
            QHeaderView::section {
                background-color: #3e3e3e;
                padding: 12px;
                border: 1px solid #444;
                font-weight: bold;
                color: #ffffff;
            }
        """)

        layout_table.addWidget(self.table)
        
        main_layout.addWidget(self.card_table)

        # Load Data
        self.load_siswa()
        self.load_nilai() # This will now load the pivot table
        
        # Apply Theme (Safe to call now)
        self.apply_theme("light")

    # Menerapkan Tema ke Halaman Nilai
    def apply_theme(self, mode):
        """Menerapkan tema light/dark."""
        self.current_theme = mode
        if mode == "dark":
            bg_color = "#2d2d2d"
            text_color = "#ffffff"
            input_bg = "#3e3e3e"
            border_color = "#555"
            header_bg = "#3e3e3e"
            
            style = f"""
            QWidget {{
                background-color: {bg_color};
                border-radius: 15px;
                color: {text_color};
            }}
            QLabel {{
                font-weight: bold;
                color: {text_color};
            }}
            QComboBox, QSpinBox, QLineEdit {{
                border: 1px solid {border_color};
                padding: 8px;
                border-radius: 8px;
                background-color: {input_bg};
                selection-background-color: {border_color};
                color: {text_color};
            }}
            QComboBox::drop-down {{ border: none; }}
            QTableWidget {{
                border: 1px solid {border_color};
                gridline-color: #888;
                color: {text_color};
                font-size: 13px;
                background-color: {bg_color};
            }}
            QHeaderView::section {{
                background-color: {header_bg};
                padding: 12px;
                border: 1px solid {border_color};
                font-weight: bold;
                color: {text_color};
            }}
            QLineEdit:read-only {{
                background-color: {input_bg};
                color: {text_color};
                border: 1px solid {border_color};
                opacity: 0.7;
            }}
            """
        else:
            bg_color = "white"
            text_color = "#333"
            input_bg = "#f9f9f9"
            border_color = "#ddd"
            header_bg = "#f8f9fa"
            
            style = f"""
            QWidget {{
                background-color: {bg_color};
                border-radius: 15px;
                color: {text_color};
            }}
            QLabel {{
                font-weight: bold;
                color: #555;
            }}
            QComboBox, QSpinBox, QLineEdit {{
                border: 1px solid {border_color};
                padding: 8px;
                border-radius: 8px;
                background-color: {input_bg};
                selection-background-color: #e0e0e0;
                color: {text_color};
            }}
            QComboBox::drop-down {{ border: none; }}
            QTableWidget {{
                border: 1px solid {border_color};
                gridline-color: #ccc;
                color: {text_color};
                font-size: 13px;
                background-color: {bg_color};
            }}
            QHeaderView::section {{
                background-color: {header_bg};
                padding: 12px;
                border: 1px solid {border_color};
                font-weight: bold;
                color: {text_color};
            }}
            QLineEdit:read-only {{
                background-color: {input_bg};
                color: {text_color};
                border: 1px solid {border_color};
                opacity: 0.7;
            }}
            """
            
        self.card_input.setStyleSheet(style)
        if hasattr(self, 'card_table'):
            self.card_table.setStyleSheet(style)
        if hasattr(self, 'table'):
            self.table.setStyleSheet(style)
            
        # Update Title
        if hasattr(self, 'lbl_title'):
             self.lbl_title.setStyleSheet(f"font-size: 18px; color: {text_color}; margin-bottom: 5px;")

    # Memuat Data Siswa ke Dropdown (ComboBox)
    def load_siswa(self):
        """Mengambil data siswa untuk ComboBox (dengan filter kelas)."""
        kelas_filter = self.combo_kelas_input.currentText()
        
        self.combo_nama.clear()
        self.combo_nama.addItem("-- Pilih Siswa --")
        
        conn = connect_db()
        cursor = conn.cursor()
        
        if kelas_filter == "Semua Kelas":
            cursor.execute("SELECT nama FROM siswa ORDER BY nama ASC")
        else:
            cursor.execute("SELECT nama FROM siswa WHERE kelas=? ORDER BY nama ASC", (kelas_filter,))
            
        data = cursor.fetchall()
        conn.close()
        for item in data:
            self.combo_nama.addItem(item[0])

    # Menghitung Nilai Raport Secara Otomatis
    def hitung_otomatis(self):
        """Menghitung nilai raport dengan bobot."""
        h1 = self.input_h1.value()
        h2 = self.input_h2.value()
        h3 = self.input_h3.value()
        uts = self.input_uts.value() # MID
        uas = self.input_uas.value() # PAS

        # Average Harian
        avg_harian = (h1 + h2 + h3) / 3
        
        # Bobot: Tugas(Harian)=30%, MID=30%, PAS=40%
        nilai_akhir = (avg_harian * 0.30) + (uts * 0.30) + (uas * 0.40)
        
        self.input_raport.setText(f"{int(nilai_akhir)}")

    # Menentukan Grade Huruf Berdasarkan Nilai Angka
    def hitung_grade(self, nilai):
        """
        Mengkonversi nilai angka menjadi grade huruf.
        
        Args:
            nilai (float): Nilai akhir siswa.
            
        Returns:
            str: Grade (A, B, C, D, E).
        """
        if nilai >= 85: return "A"
        elif nilai >= 75: return "B"
        elif nilai >= 65: return "C"
        elif nilai >= 50: return "D"
        else: return "E"

    # Memuat Data Nilai ke Tabel Pivot
    def load_nilai(self):
        """Menampilkan data nilai dalam bentuk Pivot Table (Siswa x Mapel)."""
        self.table.setRowCount(0)
        kelas_filter = self.combo_kelas_rekap.currentText()
        
        try:
            conn = connect_db()
            cursor = conn.cursor()
            
            # 1. Get All Students (Filtered)
            if kelas_filter == "Semua Kelas":
                cursor.execute("SELECT nama FROM siswa ORDER BY nama ASC")
            else:
                cursor.execute("SELECT nama FROM siswa WHERE kelas=? ORDER BY nama ASC", (kelas_filter,))
                
            students = [row[0] for row in cursor.fetchall()]
            
            # 2. Get All Grades
            cursor.execute("SELECT nama, mapel, nilai_akhir, grade FROM nilai")
            grades_data = cursor.fetchall()
            
            conn.close()

            # 3. Build Mapping: grades[nama][mapel_code] = "Nilai (Grade)"
            # Inverse map name to code
            map_name_to_code = self.subject_map
            
            grade_map = {name: {} for name in students}
            for name, mapel, nilai, grader in grades_data:
                if name in grade_map and mapel in map_name_to_code:
                    code = map_name_to_code[mapel]
                    # Format: "85 (A)"
                    grade_map[name][code] = f"{int(nilai)} ({grader})"

            # 4. Populate Table
            self.table.setRowCount(len(students))
            
            # Map values has correct order based on init
            cols = ["No", "Nama Siswa"] + list(self.subject_map.values())
            
            for row_idx, student_name in enumerate(students):
                # Col 0: No
                item_no = QTableWidgetItem(str(row_idx + 1))
                item_no.setTextAlignment(Qt.AlignCenter)
                item_no.setFlags(Qt.ItemIsEnabled)
                self.table.setItem(row_idx, 0, item_no)

                # Col 1: Name
                item_name = QTableWidgetItem(student_name)
                item_name.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                item_name.setFlags(Qt.ItemIsEnabled)
                self.table.setItem(row_idx, 1, item_name)
                
                # Cols 2..N: Subjects
                student_grades = grade_map.get(student_name, {})
                
                # Allow subject columns to start from index 2
                # cols[2:] are subject codes
                for col_idx, subject_code in enumerate(cols[2:], 2):
                    val = student_grades.get(subject_code, "-")
                    item_val = QTableWidgetItem(str(val))
                    item_val.setTextAlignment(Qt.AlignCenter)
                    item_val.setFlags(Qt.ItemIsEnabled)
                    self.table.setItem(row_idx, col_idx, item_val)
                    
        except Exception as e:
            print(f"Error loading pivot table: {e}")

    # Menyimpan Data Nilai Siswa ke Database
    def simpan_nilai(self):
        """
        Menyimpan atau memperbarui data nilai siswa ke database.
        Melakukan validasi input sebelum menyimpan.
        """
        nama = self.combo_nama.currentText()
        mapel = self.input_mapel.currentText()
        
        if nama == "-- Pilih Siswa --" or mapel == "-- Pilih Mata Pelajaran --":
            msg = QMessageBox(self)
            msg.setWindowTitle("Peringatan")
            msg.setText("Nama dan Mata Pelajaran harus dipilih!")
            msg.setIcon(QMessageBox.Warning)
            msg.setStyleSheet("""
                QMessageBox { background-color: white; }
                QLabel { color: #333; }
                QPushButton { background-color: #FFC107; color: black; padding: 6px 15px; border-radius: 4px; font-weight: bold; }
                QPushButton:hover { background-color: #FFB300; }
            """)
            msg.exec()
            return

        h1 = self.input_h1.value()
        h2 = self.input_h2.value()
        h3 = self.input_h3.value()
        uts = self.input_uts.value()
        uas = self.input_uas.value()
        
        # Calculate Logic
        avg_harian = (h1 + h2 + h3) / 3
        nilai_akhir = (avg_harian * 0.30) + (uts * 0.30) + (uas * 0.40)
        grade = self.hitung_grade(nilai_akhir)

        conn = connect_db()
        cursor = conn.cursor()
        
        try:
            # Check if exists
            cursor.execute("SELECT id FROM nilai WHERE nama=? AND mapel=?", (nama, mapel))
            exist = cursor.fetchone()

            if exist:
                # Update
                cursor.execute("""
                    UPDATE nilai 
                    SET harian1=?, harian2=?, harian3=?, uts=?, uas=?, nilai_akhir=?, grade=?, nilai=?
                    WHERE id=?
                """, (h1, h2, h3, uts, uas, nilai_akhir, grade, int(nilai_akhir), exist[0]))
            else:
                # Insert
                cursor.execute("""
                    INSERT INTO nilai (nama, mapel, harian1, harian2, harian3, uts, uas, nilai_akhir, grade, nilai)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (nama, mapel, h1, h2, h3, uts, uas, nilai_akhir, grade, int(nilai_akhir)))
            
            conn.commit()
            
            msg = QMessageBox(self)
            msg.setWindowTitle("Sukses")
            msg.setText("Data Nilai Berhasil Disimpan!")
            msg.setIcon(QMessageBox.Information)
            msg.setStyleSheet("background-color: white; color: black;")
            msg.exec()

            self.load_nilai() # Refresh table
            
            # Reset Inputs
            self.input_h1.setValue(0)
            self.input_h2.setValue(0)
            self.input_h3.setValue(0)
            self.input_uts.setValue(0)
            self.input_uas.setValue(0)
            self.input_raport.clear()
            self.combo_nama.setCurrentIndex(0)
            self.input_mapel.setCurrentIndex(0)

        except Exception as e:
            msg = QMessageBox(self)
            msg.setWindowTitle("Error")
            msg.setText(f"Gagal menyimpan: {e}")
            msg.setIcon(QMessageBox.Critical)
            msg.setStyleSheet("background-color: white; color: black;")
            msg.exec()
        finally:
            conn.close()

    # Mengedit Nilai Siswa Terpilih
    def edit_nilai(self):
        """Mengambil data dari cell yang dipilih dan memuatnya ke form input."""
        row = self.table.currentRow()
        col = self.table.currentColumn()
        
        if row < 0 or col < 2: # Col 0=No, 1=Name. Grades start at 2
            msg = QMessageBox(self)
            msg.setWindowTitle("Peringatan")
            msg.setText("Pilih nilai (sel pada kolom mata pelajaran) yang ingin diedit!")
            msg.setIcon(QMessageBox.Warning)
            msg.setStyleSheet("background-color: white; color: black;")
            msg.exec()
            return
            
        # Get Name (Col 1)
        item_nama = self.table.item(row, 1)
        if not item_nama: return
        nama = item_nama.text()
        
        # Get Mapel from Column Header
        mapel_code = self.table.horizontalHeaderItem(col).text()
        # Reverse lookup code to full name
        mapel_full = None
        for k, v in self.subject_map.items():
            if v == mapel_code:
                mapel_full = k
                break
        
        if not mapel_full: return

        # Query DB for details
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT harian1, harian2, harian3, uts, uas FROM nilai WHERE nama=? AND mapel=?", (nama, mapel_full))
        data = cursor.fetchone()
        conn.close()

        if data:
            # Populate Form
            self.combo_nama.setCurrentText(nama)
            self.input_mapel.setCurrentText(mapel_full)
            self.input_h1.setValue(data[0])
            self.input_h2.setValue(data[1])
            self.input_h3.setValue(data[2])
            self.input_uts.setValue(data[3])
            self.input_uas.setValue(data[4])
            
            msg = QMessageBox(self)
            msg.setWindowTitle("Info")
            msg.setText("Data dimuat ke form input. Silakan edit dan klik Simpan Nilai.")
            msg.setIcon(QMessageBox.Information)
            msg.setStyleSheet("background-color: white; color: black;")
            msg.exec()
        else:
            msg = QMessageBox(self)
            msg.setWindowTitle("Error")
            msg.setText("Data tidak ditemukan di database!")
            msg.setIcon(QMessageBox.Warning)
            msg.setStyleSheet("background-color: white; color: black;")
            msg.exec()

    # Menghapus Nilai Siswa Terpilih
    def hapus_nilai(self):
        """Menghapus nilai siswa yang dipilih."""
        row = self.table.currentRow()
        col = self.table.currentColumn()
        
        if row < 0 or col < 2:
            msg = QMessageBox(self)
            msg.setWindowTitle("Peringatan")
            msg.setText("Pilih nilai yang ingin dihapus!")
            msg.setIcon(QMessageBox.Warning)
            msg.setStyleSheet("background-color: white; color: black;")
            msg.exec()
            return

        item_nama = self.table.item(row, 1)
        nama = item_nama.text()
        
        mapel_code = self.table.horizontalHeaderItem(col).text()
        mapel_full = None
        for k, v in self.subject_map.items():
            if v == mapel_code:
                mapel_full = k
                break
                
        if not mapel_full: return

        confirm = QMessageBox(self)
        confirm.setWindowTitle("Konfirmasi Hapus")
        confirm.setText(f"Apakah Anda yakin ingin menghapus nilai {mapel_full} untuk {nama}?")
        confirm.setIcon(QMessageBox.Question)
        confirm.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        confirm.setStyleSheet("""
            QMessageBox { background-color: white; color: black; }
            QLabel { color: black; }
            QPushButton { background-color: #f0f0f0; color: black; border: 1px solid #ccc; padding: 5px; }
        """)
        
        if confirm.exec() == QMessageBox.Yes:
            conn = connect_db()
            cursor = conn.cursor()
            try:
                cursor.execute("DELETE FROM nilai WHERE nama=? AND mapel=?", (nama, mapel_full))
                conn.commit()
                
                msg = QMessageBox(self)
                msg.setWindowTitle("Sukses")
                msg.setText("Data berhasil dihapus.")
                msg.setIcon(QMessageBox.Information)
                msg.setStyleSheet("background-color: white; color: black;")
                msg.exec()
                
                self.load_nilai() # Refresh
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Gagal menghapus: {e}")
            finally:
                conn.close()

    # Mencari Nilai Siswa pada Tabel
    def search_nilai(self):
        """Memfilter tabel rekap nilai berdasarkan nama siswa."""
        text = self.search_input.text().lower()
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 1) # Nama ada di kolom 1
            if item and text in item.text().lower():
                self.table.setRowHidden(row, False)
            else:
                self.table.setRowHidden(row, True)

    # Mengekspor Data Nilai ke File Excel
    def export_excel(self):
        """Mengekspor data nilai ke file Excel dengan format Pivot (Leger)."""
        try:
            conn = connect_db()
            cursor = conn.cursor()
            
            # Ambil data join siswa dan nilai
            # Ambil data join siswa dan nilai
            # Kita ambil NILAI AKHIR dan GRADE
            query = """
                SELECT 
                    siswa.nama as "Nama Siswa", 
                    siswa.kelas as "Kelas",
                    nilai.mapel as "Mata Pelajaran",
                    nilai.nilai_akhir,
                    nilai.grade
                FROM nilai
                JOIN siswa ON nilai.nama = siswa.nama
                ORDER BY siswa.kelas ASC, siswa.nama ASC
            """
            
            cursor.execute(query)
            data = cursor.fetchall()
            
            # Format data untuk DataFrame: Gabungkan Nilai + Grade
            formatted_data = []
            for row in data:
                # row = (nama, kelas, mapel, nilai, grade)
                nilai_grade = f"{int(row[3])} ({row[4]})"
                formatted_data.append([row[0], row[1], row[2], nilai_grade])

            columns = ["Nama Siswa", "Kelas", "Mata Pelajaran", "Nilai"]
            
            if not formatted_data:
                QMessageBox.warning(self, "Peringatan", "Tidak ada data nilai untuk diekspor!")
                conn.close()
                return

            df = pd.DataFrame(formatted_data, columns=columns)
            conn.close()
            
            # Pivot Data
            # Index: Nama, Kelas
            # Columns: Mata Pelajaran
            # Values: Nilai
            df_pivot = df.pivot_table(
                index=["Nama Siswa", "Kelas"], 
                columns="Mata Pelajaran", 
                values="Nilai",
                aggfunc='first' # Ambil nilai pertama jika ada duplikat (seharusnya tidak ada)
            ).reset_index()
            
            # Isi nilai kosong dengan strip atau 0
            df_pivot = df_pivot.fillna("-")

            # Buka dialog simpan file
            file_name, _ = QFileDialog.getSaveFileName(self, "Simpan File Excel", "", "Excel Files (*.xlsx)")
            
            if file_name:
                if not file_name.endswith(".xlsx"):
                    file_name += ".xlsx"
                
                # Menggunakan ExcelWriter untuk auto-adjust column width (opsional tapi bagus untuk kerapian)
                # Jika openpyxl tersedia, pandas otomatis menggunakannya
                with pd.ExcelWriter(file_name, engine='openpyxl') as writer:
                    df_pivot.to_excel(writer, index=False, sheet_name="Leger Nilai")
                    
                    # Auto-adjust column width
                    worksheet = writer.sheets["Leger Nilai"]
                    for column in worksheet.columns:
                        max_length = 0
                        column = [cell for cell in column]
                        try:
                            for cell in column:
                                if len(str(cell.value)) > max_length:
                                    max_length = len(str(cell.value))
                        except:
                            pass
                        adjusted_width = (max_length + 2)
                        worksheet.column_dimensions[column[0].column_letter].width = adjusted_width

                QMessageBox.information(self, "Sukses", f"Data berhasil diekspor (Format Leger) ke:\n{file_name}")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal mengekspor data: {e}")
