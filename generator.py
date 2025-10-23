import sys
from src import EmployeeGeneratorApp
from PySide6.QtWidgets import QApplication


def start_generator_script():
    app = QApplication(sys.argv)
    window = EmployeeGeneratorApp()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    start_generator_script()
