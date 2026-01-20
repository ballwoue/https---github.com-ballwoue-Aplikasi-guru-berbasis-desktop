
import sys
from PySide6.QtWidgets import QApplication
from jadwal import JadwalPelajaran

def verify_jadwal():
    app = QApplication(sys.argv)
    jadwal_widget = JadwalPelajaran()
    
    # Check column count
    col_count = jadwal_widget.table.columnCount()
    print(f"Column count: {col_count}")
    if col_count != 7:
        print("FAILED: Column count should be 7")
        return

    # Check headers
    headers = []
    for i in range(col_count):
        headers.append(jadwal_widget.table.horizontalHeaderItem(i).text())
    
    print(f"Headers: {headers}")
    expected_headers = ["ID", "No", "Hari", "Jam Mulai", "Jam Selesai", "Mata Pelajaran", "Kelas"]
    if headers != expected_headers:
        print(f"FAILED: Headers do not match. Expected: {expected_headers}")
        return

    # Check if vertical header is hidden
    is_v_header_hidden = jadwal_widget.table.verticalHeader().isHidden()
    print(f"Vertical header hidden: {is_v_header_hidden}")
    if not is_v_header_hidden:
         print("FAILED: Vertical header should be hidden")
         return

    print("VERIFICATION SUCCESSFUL")

if __name__ == "__main__":
    verify_jadwal()
