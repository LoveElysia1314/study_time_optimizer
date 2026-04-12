import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from study_time_optimizer.main_window import StudyOptimizerApp

if __name__ == "__main__":
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    app = QApplication(sys.argv)
    window = StudyOptimizerApp()
    window.show()
    sys.exit(app.exec())
