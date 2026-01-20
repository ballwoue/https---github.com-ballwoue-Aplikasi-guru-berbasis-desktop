from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, 
    QTableWidgetItem, QLabel, QLineEdit, QComboBox, QMessageBox, 
    QHeaderView, QFormLayout, QDialog, QTimeEdit
)
from PySide6.QtCore import Qt, QTime
import sqlite3
from database import connect_db

class JadwalPelajaran(QWidget):
    # Inisialisasi Halaman Jadwal Pelajaran
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        
        # Header
        self.label_judul = QLabel("Jadwal Pelajaran")
        self.label_judul.setStyleSheet("font-size: 18px; font-weight: bold;")
        self.layout.addWidget(self.label_judul)

        # Form Input (Simple inline or via dialog? Let's use a button to open dialog for cleaner UI)
        self.btn_tambah = QPushButton("Tambah Jadwal")
        self.btn_tambah.clicked.connect(self.show_add_dialog)
        self.layout.addWidget(self.btn_tambah)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "No", "Hari", "Jam Mulai", "Jam Selesai", "Mata Pelajaran", "Kelas"])
        
        # Resize Modes
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch) # Default stretch
        header.setSectionResizeMode(1, QHeaderView.Fixed) # No
        
        self.table.setColumnWidth(1, 40) # Small width for No
        
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True) # Show grid lines
        self.table.hideColumn(0) # Hide ID
        
        
        # Apply Theme (Safe to call now)
        self.apply_theme("light")
        self.layout.addWidget(self.table)
        
        # Edit Button
        self.btn_edit = QPushButton("Edit Jadwal Terpilih")
        self.btn_edit.clicked.connect(self.edit_data)
        self.btn_edit.setStyleSheet("background-color: #FFF9C4; color: #FBC02D;") # Yellowish
        self.layout.addWidget(self.btn_edit)
        
        # Delete Button
        self.btn_delete = QPushButton("Hapus Jadwal Terpilih")
        self.btn_delete.clicked.connect(self.delete_data)
        self.btn_delete.setStyleSheet("background-color: #ffcccc; color: red;")
        self.layout.addWidget(self.btn_delete)

        self.load_data()
        
    # Menerapkan Tema ke Halaman Jadwal
    def apply_theme(self, mode):
        """Menerapkan tema light/dark."""
        if mode == "dark":
            bg_color = "#2d2d2d"
            text_color = "#ffffff"
            input_bg = "#3e3e3e"
            border_color = "#555"
            header_bg = "#3e3e3e"
            title_color = "#ffffff"
            btn_bg = "#FFF9C4"
            btn_text = "#FBC02D"
        else:
            bg_color = "white"
            text_color = "#333"
            input_bg = "#FAFAFA"
            border_color = "#CCC"
            header_bg = "#F0F0F0"
            title_color = "#333"
            btn_bg = "#FFF9C4"
            btn_text = "#FBC02D"
            
        style = f"""
            QWidget {{
                background-color: {bg_color};
                border-radius: 10px;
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
                font-weight: bold;
            }}
            QTableWidget::item {{
                border-bottom: 1px solid {border_color};
            }}
        """
        # Note: We need to set style on specific children or use a container if QWidget style is too broad
        # But for now, let's target table directly or use self.setStyleSheet if it doesn't break layout
        if hasattr(self, 'table'):
            self.table.setStyleSheet(style)
        
        if hasattr(self, 'label_judul'):
            self.label_judul.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {title_color};")

    # Memuat Data Jadwal dari Database
    def load_data(self):
        self.table.setRowCount(0)
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM jadwal ORDER BY CASE WHEN hari = 'Senin' THEN 1 WHEN hari = 'Selasa' THEN 2 WHEN hari = 'Rabu' THEN 3 WHEN hari = 'Kamis' THEN 4 WHEN hari = 'Jumat' THEN 5 WHEN hari = 'Sabtu' THEN 6 ELSE 7 END, jam_mulai")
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
            
            # Data Columns (Hari, Jam Mulai, Jam Selesai, Mapel, Kelas)
            # row_data indexes: 0=id, 1=hari, 2=jam_mulai, 3=jam_selesai, 4=mapel, 5=kelas
            for col_idx, data in enumerate(row_data[1:], start=2):
                item = QTableWidgetItem(str(data))
                item.setTextAlignment(Qt.AlignCenter) # Center Align ALL
                self.table.setItem(row_idx, col_idx, item)

    # Menampilkan Dialog Tambah Jadwal
    def show_add_dialog(self):
        dialog = TambahJadwalDialog(self)
        if dialog.exec():
            self.load_data()

    # Mengedit Jadwal yang Terpilih
    def edit_data(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Peringatan", "Pilih data yang akan diedit!")
            return
            
        # Get data from table
        # Columns: ["ID", "No", "Hari", "Jam Mulai", "Jam Selesai", "Mata Pelajaran", "Kelas"]
        id_jadwal = self.table.item(current_row, 0).text()
        hari = self.table.item(current_row, 2).text()
        jam_mulai = self.table.item(current_row, 3).text()
        jam_selesai = self.table.item(current_row, 4).text()
        mapel = self.table.item(current_row, 5).text()
        kelas = self.table.item(current_row, 6).text()
        
        data = {
            "id": id_jadwal,
            "hari": hari,
            "jam_mulai": jam_mulai,
            "jam_selesai": jam_selesai,
            "mapel": mapel,
            "kelas": kelas
        }
        
        dialog = TambahJadwalDialog(self, schedule_data=data)
        if dialog.exec():
            self.load_data()

    # Menghapus Jadwal yang Terpilih
    def delete_data(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Peringatan", "Pilih data yang akan dihapus!")
            return
        
        id_jadwal = self.table.item(current_row, 0).text()
        confirm = QMessageBox.question(self, "Konfirmasi", "Yakin ingin menghapus jadwal ini?", QMessageBox.Yes | QMessageBox.No)
        
        if confirm == QMessageBox.Yes:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM jadwal WHERE id=?", (id_jadwal,))
            conn.commit()
            conn.close()
            self.load_data()
            QMessageBox.information(self, "Sukses", "Data berhasil dihapus.")

class TambahJadwalDialog(QDialog):
    # Inisialisasi Dialog Tambah/Edit Jadwal
    def __init__(self, parent=None, schedule_data=None):
        super().__init__(parent)
        self.schedule_data = schedule_data
        self.setWindowTitle("Tambah Jadwal" if not schedule_data else "Edit Jadwal")
        self.setFixedSize(400, 300)
        
        layout = QFormLayout(self)
        
        self.combo_hari = QComboBox()
        self.combo_hari.addItems(["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"])
        
        self.time_mulai = QTimeEdit()
        self.time_mulai.setDisplayFormat("HH:mm")
        
        self.time_selesai = QTimeEdit()
        self.time_selesai.setDisplayFormat("HH:mm")

        self.input_mapel = QLineEdit()
        self.input_kelas = QLineEdit()
        
        # Pre-fill if editing
        if schedule_data:
            self.combo_hari.setCurrentText(schedule_data['hari'])
            self.time_mulai.setTime(QTime.fromString(schedule_data['jam_mulai'], "HH:mm"))
            self.time_selesai.setTime(QTime.fromString(schedule_data['jam_selesai'], "HH:mm"))
            self.input_mapel.setText(schedule_data['mapel'])
            self.input_kelas.setText(schedule_data['kelas'])
        
        layout.addRow("Hari:", self.combo_hari)
        layout.addRow("Jam Mulai:", self.time_mulai)
        layout.addRow("Jam Selesai:", self.time_selesai)
        layout.addRow("Mata Pelajaran:", self.input_mapel)
        layout.addRow("Kelas:", self.input_kelas)
        
        btn_save = QPushButton("Simpan")
        btn_save.clicked.connect(self.save)
        layout.addWidget(btn_save)

    # Menyimpan Data Jadwal ke Database
    def save(self):
        hari = self.combo_hari.currentText()
        jam_mulai = self.time_mulai.text()
        jam_selesai = self.time_selesai.text()
        mapel = self.input_mapel.text()
        kelas = self.input_kelas.text()
        
        if not mapel or not kelas:
            QMessageBox.warning(self, "Error", "Semua field harus diisi!")
            return
            
        conn = connect_db()
        cursor = conn.cursor()
        
        if self.schedule_data:
            # Update
            cursor.execute("""
                UPDATE jadwal 
                SET hari=?, jam_mulai=?, jam_selesai=?, mata_pelajaran=?, kelas=?
                WHERE id=?
            """, (hari, jam_mulai, jam_selesai, mapel, kelas, self.schedule_data['id']))
        else:
            # Insert
            cursor.execute("INSERT INTO jadwal (hari, jam_mulai, jam_selesai, mata_pelajaran, kelas) VALUES (?, ?, ?, ?, ?)",
                           (hari, jam_mulai, jam_selesai, mapel, kelas))
        
        conn.commit()
        conn.close()
        self.accept()
