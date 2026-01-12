# main.py
import sys
from PyQt6.QtWidgets import QApplication
from ui.main_window import SlideNovaWindow

def main():
    app = QApplication(sys.argv)
    win = SlideNovaWindow()
    win.show()
    sys.exit(app.exec())
    win.check_env_file()

if __name__ == "__main__":
    main()
