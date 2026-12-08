
import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QLabel, QPushButton
)
from PySide6.QtCore import Qt


class ExponentialsSimulation(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Exponentials Simulation")
        self.resize(900, 650)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(60, 50, 60, 50)

        title = QLabel("Exponentials Simulation")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            "font-size: 34px; font-weight: bold;"
        )
        layout.addWidget(title)

        subtitle = QLabel(
            "Explore mathematical patterns and growth!"
        )
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("font-size: 18px;")
        layout.addWidget(subtitle)

        levels = [
            ("Grades K-2", "Robot and Block Stacking"),
            ("Grades 3-5", "Functions and Graphs"),
            ("Grades 6-8", "Bacteria Growth Experiments"),
        ]

        for grade, description in levels:
            button = QPushButton(
                f"{grade}\n{description}"
            )
            button.setMinimumHeight(100)
            button.setStyleSheet("""
                QPushButton {
                    background-color: #2563eb;
                    color: white;
                    font-size: 20px;
                    font-weight: bold;
                    border-radius: 14px;
                }
                QPushButton:hover {
                    background-color: #1d4ed8;
                }
                QPushButton:pressed {
                    background-color: #1e40af;
                }
            """)

            button.clicked.connect(
                lambda checked=False, g=grade:
                self.open_level(g)
            )
            layout.addWidget(button)

        layout.addStretch()

   
    def open_level(self, grade):
        from PySide6.QtWidgets import QMessageBox

        if grade == "Grades K-2":
            from simulations.grades_k2 import GradesK2

            self.k2_window = GradesK2()
            self.k2_window.show()
        else:
            QMessageBox.information(
                self,
                grade,
                f"{grade} simulation will be developed next."
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = ExponentialsSimulation()
    window.show()

    sys.exit(app.exec())
