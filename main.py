import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from login import LoginWindow
from database import create_table

# Fungsi Utama Aplikasi
def main():
    """Fungsi utama untuk menjalankan aplikasi."""
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon("assets/app_icon.ico"))
    create_table()
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
