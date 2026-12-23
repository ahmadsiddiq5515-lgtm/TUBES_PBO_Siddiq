import sys
import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
from PySide6.QtWidgets import QApplication, QMessageBox
from database.db import initialize
from core.window import MorphiaWindow
from services.auth import ensure_default_admin

def main():
    app=QApplication(sys.argv)
    app.setApplicationName('MORPHIA')
    try:
        initialize()
        ensure_default_admin()
        window=MorphiaWindow(app)
        window.show()
        sys.exit(app.exec())
    except Exception as exc:
        QMessageBox.critical(None,'MORPHIA - Database connection failed',f'Tidak dapat terhubung ke MySQL.\n\n{exc}\n\nPastikan MySQL XAMPP aktif, database morphia_db sudah diimpor, dan file .env benar.')
        raise
if __name__=='__main__': main()
