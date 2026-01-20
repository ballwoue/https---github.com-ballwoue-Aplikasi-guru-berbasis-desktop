from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QMessageBox, QDialog, QFormLayout
)
from PySide6.QtCore import Qt, QPropertyAnimation
from PySide6.QtGui import QFont
from dashboard import DashboardWindow
from database import check_login, register_user

class RegisterDialog(QDialog):
    # Inisialisasi Dialog Registrasi
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Daftar Akun Baru")
        self.setFixedSize(350, 400) # Increased height
        self.setStyleSheet("background-color: white;")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        title = QLabel("Daftar Akun")
        title.setFont(QFont("Poppins", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #1E88E5; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # Stylesheet for inputs
        input_style = """
            QLineEdit {
                color: black;
                background-color: white;
                border: 1px solid #BDBDBD;
                border-radius: 6px;
                padding: 8px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 1px solid #1E88E5;
            }
        """
        
        # Username
        lbl_user = QLabel("Username")
        lbl_user.setStyleSheet("color: #333; font-weight: bold; font-size: 12px;")
        self.input_user = QLineEdit()
        self.input_user.setPlaceholderText("Masukkan Username")
        self.input_user.setStyleSheet(input_style)
        layout.addWidget(lbl_user)
        layout.addWidget(self.input_user)
        
        # Password
        lbl_pass = QLabel("Password")
        lbl_pass.setStyleSheet("color: #333; font-weight: bold; font-size: 12px;")
        self.input_pass = QLineEdit()
        self.input_pass.setEchoMode(QLineEdit.Password)
        self.input_pass.setPlaceholderText("Masukkan Password")
        self.input_pass.setStyleSheet(input_style)
        layout.addWidget(lbl_pass)
        layout.addWidget(self.input_pass)
        
        # Confirm Password
        lbl_confirm = QLabel("Konfirmasi Password")
        lbl_confirm.setStyleSheet("color: #333; font-weight: bold; font-size: 12px;")
        self.input_confirm = QLineEdit()
        self.input_confirm.setEchoMode(QLineEdit.Password)
        self.input_confirm.setPlaceholderText("Ulangi Password")
        self.input_confirm.setStyleSheet(input_style)
        layout.addWidget(lbl_confirm)
        layout.addWidget(self.input_confirm)
        
        layout.addSpacing(10)
        
        btn_register = QPushButton("DAFTAR")
        btn_register.setCursor(Qt.PointingHandCursor)
        btn_register.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #388E3C;
            }
        """)
        btn_register.clicked.connect(self.register)
        layout.addWidget(btn_register)

    # Proses Pendaftaran Akun
    def register(self):
        username = self.input_user.text().strip()
        password = self.input_pass.text().strip()
        confirm = self.input_confirm.text().strip()
        
        if not username or not password or not confirm:
            msg = QMessageBox(self)
            msg.setWindowTitle("Peringatan")
            msg.setText("Semua field harus diisi!")
            msg.setIcon(QMessageBox.Warning)
            msg.setStyleSheet("""
                QMessageBox { background-color: white; }
                QLabel { color: #333; font-size: 12px; }
                QPushButton {
                    background-color: #FFC107; color: black;
                    padding: 5px 15px; border-radius: 4px; font-weight: bold;
                }
                QPushButton:hover { background-color: #FFB300; }
            """)
            msg.exec()
            return
            
        if password != confirm:
            msg = QMessageBox(self)
            msg.setWindowTitle("Error")
            msg.setText("Password dan Konfirmasi tidak cocok!")
            msg.setIcon(QMessageBox.Warning)
            msg.setStyleSheet("""
                QMessageBox { background-color: white; }
                QLabel { color: #333; font-size: 12px; }
                QPushButton {
                    background-color: #D32F2F; color: white;
                    padding: 5px 15px; border-radius: 4px; font-weight: bold;
                }
                QPushButton:hover { background-color: #B71C1C; }
            """)
            msg.exec()
            return
            
        if register_user(username, password):
            msg = QMessageBox(self)
            msg.setWindowTitle("Sukses")
            msg.setText("Akun berhasil dibuat! Silakan login.")
            msg.setIcon(QMessageBox.Information)
            msg.setStyleSheet("""
                QMessageBox { background-color: white; }
                QLabel { color: #333; font-size: 12px; }
                QPushButton {
                    background-color: #4CAF50; color: white;
                    padding: 5px 15px; border-radius: 4px; font-weight: bold;
                }
                QPushButton:hover { background-color: #388E3C; }
            """)
            msg.exec()
            self.accept()
        else:
            msg = QMessageBox(self)
            msg.setWindowTitle("Gagal")
            msg.setText("Username sudah digunakan!")
            msg.setIcon(QMessageBox.Critical)
            msg.setStyleSheet("""
                QMessageBox { background-color: white; }
                QLabel { color: #333; font-size: 12px; }
                QPushButton {
                    background-color: #D32F2F; color: white;
                    padding: 5px 15px; border-radius: 4px; font-weight: bold;
                }
                QPushButton:hover { background-color: #B71C1C; }
            """)
            msg.exec()


class LoginWindow(QWidget):
    # Inisialisasi Jendela Login
    def __init__(self):
        """Inisialisasi jendela login."""
        super().__init__()

        self.setWindowTitle("ALAGAD")
        self.resize(420, 560) # Increased height for register button
        self.setStyleSheet("background-color: white;")

        # ===== LAYOUT =====
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(15)

        # ===== JUDUL =====
        title = QLabel("Aplikasi Akademik Guru")
        title.setFont(QFont("Poppins", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #1E88E5;")

        subtitle = QLabel("Silakan login untuk melanjutkan")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: gray; font-size: 11px;")

        # ===== INPUT NAMA =====
        self.nama = QLineEdit()
        self.nama.setPlaceholderText("Masukkan Nama")
        self.nama.setFixedWidth(320) # Fixed width for inputs so they don't stretch
        self.nama.setStyleSheet("""
            QLineEdit {
                color: black;
                background-color: white;
                border: 1px solid #BDBDBD;
                border-radius: 6px;
                padding: 8px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 1px solid #1E88E5;
            }
        """)

        # ===== INPUT PASSWORD =====
        self.password = QLineEdit()
        self.password.setPlaceholderText("Masukkan Password")
        self.password.setEchoMode(QLineEdit.Password)
        self.password.setFixedWidth(320)
        self.password.setStyleSheet("""
            QLineEdit {
                color: black;
                background-color: white;
                border: 1px solid #BDBDBD;
                border-radius: 6px;
                padding: 8px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 1px solid #1E88E5;
            }
        """)

        # ===== BUTTON LOGIN =====
        btn_login = QPushButton("LOGIN")
        btn_login.setCursor(Qt.PointingHandCursor)
        btn_login.setFixedWidth(320)
        btn_login.setStyleSheet("""
            QPushButton {
                background-color: #1E88E5;
                color: white;
                padding: 10px;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1565C0;
            }
        """)
        btn_login.clicked.connect(self.login)
        
        # ===== BUTTON REGISTER =====
        btn_register = QPushButton("DAFTAR AKUN")
        btn_register.setCursor(Qt.PointingHandCursor)
        btn_register.setFixedWidth(320)
        btn_register.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #1E88E5;
                padding: 10px;
                border: 2px solid #1E88E5;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #E3F2FD;
            }
        """)
        btn_register.clicked.connect(self.show_register)

        # ===== FOOTER =====
        footer = QLabel("Aplikasi ini dikembangkan oleh : lQBAL Tech")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color: gray; font-size: 10px;")

        # ===== ADD TO LAYOUT =====
        layout.addStretch()
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(30)
        layout.addWidget(self.nama, 0, Qt.AlignCenter) # Center widget
        layout.addWidget(self.password, 0, Qt.AlignCenter)
        layout.addWidget(btn_login, 0, Qt.AlignCenter)
        layout.addWidget(btn_register, 0, Qt.AlignCenter)
        layout.addSpacing(25)
        layout.addWidget(footer)
        layout.addStretch()

        # ===== ANIMASI =====
        self.animasi_masuk()

    # ===== ANIMASI FADE IN =====
    # Animasi Fade In saat Masuk
    def animasi_masuk(self):
        """Menjalankan animasi fade-in saat aplikasi dibuka."""
        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(700)
        self.anim.setStartValue(0)
        self.anim.setEndValue(1)
        self.anim.start()

    # ===== PROSES LOGIN =====
    # Proses Login User
    def login(self):
        """Memproses login dengan memeriksa nama dan password."""
        nama = self.nama.text().strip()
        password = self.password.text().strip()

        if nama == "" or password == "":
            msg = QMessageBox(self)
            msg.setWindowTitle("Peringatan")
            msg.setText("Silakan masukkan nama dan password!")
            msg.setIcon(QMessageBox.Warning)
            msg.setStyleSheet("""
                QMessageBox {
                    background-color: white;
                }
                QLabel {
                    color: #333;
                    font-size: 12px;
                }
                QPushButton {
                    background-color: #FFC107;
                    color: black;
                    padding: 5px 15px;
                    border-radius: 4px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #FFB300;
                }
            """)
            msg.exec()
            return

        # Use database check instead of hardcoded
        if check_login(nama, password):
            self.dashboard = DashboardWindow()
            self.dashboard.show()
            self.close()
        else:
            msg = QMessageBox(self)
            msg.setWindowTitle("Login Gagal")
            msg.setText("Username atau Password salah!")
            msg.setIcon(QMessageBox.Critical)
            msg.setStyleSheet("""
                QMessageBox {
                    background-color: white;
                }
                QLabel {
                    color: #333;
                    font-size: 12px;
                }
                QPushButton {
                    background-color: #D32F2F;
                    color: white;
                    padding: 5px 15px;
                    border-radius: 4px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #B71C1C;
                }
            """)
            msg.exec()

    # Menampilkan Dialog Registrasi
    def show_register(self):
        """Menampilkan dialog registrasi."""
        dialog = RegisterDialog(self)
        dialog.exec()
