
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSpinBox,
    QGraphicsView, QGraphicsScene
)
from PySide6.QtCore import (
    Qt, QTimer, QPointF,
    QPropertyAnimation, QEasingCurve
)
from PySide6.QtGui import QColor, QBrush, QPen


class GradesK2(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Grades K-2: Block Stacking")
        self.resize(950, 650)

        self.k = 1
        self.current_stack = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.add_stack)

        layout = QVBoxLayout(self)

        title = QLabel("Robot Block Stacking")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold;"
        )
        layout.addWidget(title)

        instructions = QLabel(
            "Watch how the number of blocks grows!"
        )
        instructions.setAlignment(Qt.AlignCenter)
        layout.addWidget(instructions)

        controls = QHBoxLayout()

        controls.addWidget(QLabel("Choose k:"))

        self.k_input = QSpinBox()
        self.k_input.setRange(1, 9)
        self.k_input.setValue(1)
        controls.addWidget(self.k_input)

        self.start_button = QPushButton("Start")
        self.pause_button = QPushButton("Pause")
        self.reset_button = QPushButton("Reset")

        controls.addWidget(self.start_button)
        controls.addWidget(self.pause_button)
        controls.addWidget(self.reset_button)

        layout.addLayout(controls)

        self.scene = QGraphicsScene(self)
        self.view = QGraphicsView(self.scene)
        self.view.setMinimumHeight(420)
        layout.addWidget(self.view)

        self.status = QLabel("Press Start to begin!")
        self.status.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status)

        self.start_button.clicked.connect(self.start)
        self.pause_button.clicked.connect(self.pause)
        self.reset_button.clicked.connect(self.reset)

    def start(self):
        if self.current_stack >= 10:
            self.reset()

        if self.current_stack == 0:
            self.k = self.k_input.value()

        self.k_input.setEnabled(False)
        self.timer.start(800)
        self.status.setText("Building stacks...")

    def pause(self):
        self.timer.stop()
        self.status.setText("Simulation paused.")

    def reset(self):
        self.timer.stop()
        self.current_stack = 0
        self.scene.clear()
        self.k_input.setEnabled(True)
        self.status.setText("Press Start to begin!")

   


    def draw_robot(self, x_position):
       
        # Create the robot only once.
        if hasattr(self, "robot_group"):
            return

        self.robot_items = []

        # Robot head
        head = self.scene.addRect(
            x_position, 35, 50, 45,
            QPen(QColor("#1e3a8a")),
            QBrush(QColor("#93c5fd"))
        )

        # Robot eyes
        eye1 = self.scene.addEllipse(
            x_position + 10, 48, 8, 8,
            QPen(QColor("#111827")),
            QBrush(QColor("#111827"))
        )

        eye2 = self.scene.addEllipse(
            x_position + 32, 48, 8, 8,
            QPen(QColor("#111827")),
            QBrush(QColor("#111827"))
        )

        # Robot body
        body = self.scene.addRect(
            x_position + 5, 80, 40, 45,
            QPen(QColor("#1e3a8a")),
            QBrush(QColor("#60a5fa"))
        )

        # Robot legs
        leg1 = self.scene.addRect(
            x_position + 10, 125, 10, 20,
            QPen(QColor("#1e3a8a")),
            QBrush(QColor("#60a5fa"))
        )

        leg2 = self.scene.addRect(
            x_position + 30, 125, 10, 20,
            QPen(QColor("#1e3a8a")),
            QBrush(QColor("#60a5fa"))
        )

        self.robot_items = [
            head, eye1, eye2, body, leg1, leg2
        ]


   
    def animate_robot(self, target_x):
        from PySide6.QtWidgets import QGraphicsItemGroup

        if not hasattr(self, "robot_group"):
            self.draw_robot(0)

            self.robot_group = QGraphicsItemGroup()
            self.scene.addItem(self.robot_group)

            for item in self.robot_items:
                self.robot_group.addToGroup(item)

        # Move the robot smoothly using small position updates.
        if hasattr(self, "movement_timer"):
            self.movement_timer.stop()

        self.robot_target_x = target_x
        self.robot_start_x = self.robot_group.pos().x()
        self.robot_step = 0
        self.robot_total_steps = 20

        if not hasattr(self, "movement_timer"):
            self.movement_timer = QTimer(self)
            self.movement_timer.timeout.connect(
                self.update_robot_position
            )

        self.movement_timer.start(25)

    def update_robot_position(self):
        self.robot_step += 1

        progress = min(
            self.robot_step / self.robot_total_steps, 1.0
        )

        # Smooth acceleration and deceleration.
        eased = progress * progress * (3 - 2 * progress)

        new_x = self.robot_start_x + (
            self.robot_target_x - self.robot_start_x
        ) * eased

        self.robot_group.setPos(new_x, 0)

        if progress >= 1.0:
            self.movement_timer.stop()


    def add_stack(self):
        if self.current_stack >= 10:
            self.timer.stop()
            self.k_input.setEnabled(True)
            self.status.setText(
                "All 10 stacks completed!"
            )
            return

        self.current_stack += 1

        x = self.current_stack
        y = self.k * x

        # Use a shared scale so relative heights remain correct.
        max_blocks = self.k * 10
        scale = min(18, 310 / max_blocks)

        stack_width = 55
        spacing = 80
        baseline = 350
        left = 25 + (x - 1) * spacing
        self.animate_robot(left)
        color = QColor("#60a5fa")

        for block in range(y):
            block_height = scale
            top = baseline - (block + 1) * block_height

            self.scene.addRect(
                left,
                top,
                stack_width,
                block_height,
                QPen(QColor("#1d4ed8")),
                QBrush(color)
            )

        label = self.scene.addText(f"x={x}\ny={y}")
        label.setPos(left, baseline + 8)

        self.scene.setSceneRect(0, 0, 850, 420)

        self.status.setText(
            f"Stack {x}: {y} blocks"
        )

        if self.current_stack == 10:
            self.timer.stop()
            self.k_input.setEnabled(True)
            self.status.setText(
                "Great job! All 10 stacks are complete."
            )
