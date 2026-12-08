
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSpinBox, QLineEdit,
    QGraphicsView, QGraphicsScene
)

from PySide6.QtTextToSpeech import QTextToSpeech

from PySide6.QtCore import (
    Qt, QTimer, QPointF,
    QPropertyAnimation, QEasingCurve
)
from PySide6.QtGui import QColor, QBrush, QPen


class GradesK2(QWidget):
    def __init__(self):
        super().__init__()

        # Initialize text-to-speech for robot instructions
        self.voice = QTextToSpeech(self)
        self.voice.setRate(-0.2)
        self.voice.setVolume(0.8)
        self.voice_enabled = True


        self.setWindowTitle("Grades K-2: Block Stacking")
        self.resize(950, 650)

        self.k = 1
        self.current_stack = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.add_stack)
        # Timer for placing individual blocks
        self.block_timer = QTimer(self)
        self.block_timer.timeout.connect(self.place_next_block)
        self.blocks_placed = 0
        self.blocks_target = 0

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
        self.counting_button = QPushButton("Basic Counting (1–10)")
        self.counting_button.setStyleSheet(
          "background-color: #2563eb;"
          "color: white;"
          "font-size: 14px;"
          "font-weight: bold;"
          "padding: 10px;"
          "border-radius: 8px;"
        )
        controls.addWidget(self.counting_button)

        self.start_button = QPushButton("Start")
        self.start_button.setStyleSheet(
            "background-color: #22c55e;"
            "color: white;"
            "font-size: 16px;"
            "font-weight: bold;"
            "padding: 10px;"
            "border-radius: 8px;"
        )
        self.pause_button = QPushButton("Pause")

        self.pause_button.setStyleSheet(
            "background-color: #f59e0b;"
            "color: white;"
            "font-size: 16px;"
            "font-weight: bold;"
            "padding: 10px;"
            "border-radius: 8px;"
        )

        self.reset_button = QPushButton("Reset")

        self.reset_button.setStyleSheet(
            "background-color: #ef4444;"
            "color: white;"
            "font-size: 16px;"
            "font-weight: bold;"
            "padding: 10px;"
            "border-radius: 8px;"
        )


        # Button to control robot voice
        self.mute_button = QPushButton("Mute Voice")
        self.mute_button.clicked.connect(self.toggle_voice)


        controls.addWidget(self.start_button)
        controls.addWidget(self.pause_button)
        controls.addWidget(self.reset_button)
        controls.addWidget(self.mute_button)

        layout.addLayout(controls)

        self.scene = QGraphicsScene(self)
        self.view = QGraphicsView(self.scene)
        self.view.setMinimumHeight(420)
        layout.addWidget(self.view)

        self.status = QLabel("Press Start to begin!")
        self.status.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status)

        self.start_button.clicked.connect(self.start)
        self.counting_button.clicked.connect(self.start_basic_counting)
        self.pause_button.clicked.connect(self.pause)
        self.reset_button.clicked.connect(self.reset)


        # Interactive multiplication question
        self.question_stack = 5

        self.question_label = QLabel(
            "Question: How many blocks will Stack 5 have?"
        )

        # Separate feedback for student answers
        self.feedback_label = QLabel("")
        self.feedback_label.setStyleSheet(
            "font-weight: bold; font-size: 14px;"
        )

    
        self.answer_input = QLineEdit()
        self.answer_input.setPlaceholderText(
            "Enter your answer here"
        )

        self.check_answer_button = QPushButton(
            "Check Answer"
        )

        # Button to generate another multiplication question
        self.next_question_button = QPushButton(
            "Next Question"
        )

        self.next_question_button.clicked.connect(
            self.generate_question
        )

        self.check_answer_button.clicked.connect(
            self.check_answer
        )
        # Display the interactive question area
        question_layout = QHBoxLayout()
        question_layout.addWidget(self.question_label)
        question_layout.addWidget(self.answer_input)
        question_layout.addWidget(self.check_answer_button)
        question_layout.addWidget(self.next_question_button)

        self.layout().addLayout(question_layout)
        self.layout().addWidget(self.feedback_label)

    def toggle_voice(self):
        if self.voice_enabled:
            self.voice_enabled = False
            self.voice.stop()
            self.voice.setVolume(0.0)
            self.mute_button.setText("Unmute Voice")
        else:
            self.voice_enabled = True
            self.voice.setVolume(0.8)
            self.mute_button.setText("Mute Voice")


    def generate_question(self):
        import random

        self.question_stack = random.randint(1, 10)

        self.question_label.setText(
            f"Question: How many blocks will Stack "
            f"{self.question_stack} have?"
        )

        self.answer_input.clear()
        self.feedback_label.clear()

   
    def check_answer(self):
        correct_answer = self.k * self.question_stack
        student_answer = self.answer_input.text().strip()

        if not student_answer.isdigit():
            self.feedback_label.setText(
                "Please enter a whole number."
            )
            return

        if int(student_answer) == correct_answer:
            self.feedback_label.setText(
                "Correct! Great job!"
            )
            self.voice.say("Correct! Great job!")
            self.feedback_label.setStyleSheet(
                "color: green; font-weight: bold; font-size: 14px;"
            )
        else:
            self.feedback_label.setText(
                "Try again! Count the blocks."
            )
            self.voice.say("Try again! Count the blocks.")
            self.feedback_label.setStyleSheet(
                "color: red; font-weight: bold; font-size: 14px;"
            )
    def start_basic_counting(self):
        self.reset()
        self.k_input.setValue(1)
        self.start()
    def start(self):
        # Restart after all ten stacks are completed.
        if self.current_stack >= 10:
            self.reset()

        # Resume an unfinished stack after Pause.
        if (
            self.block_timer.isActive() is False
            and 0 < self.blocks_placed < self.blocks_target
        ):
            self.block_timer.start(100)
            self.status.setText("Resuming stack construction...")
            return

        # Read the multiplier when beginning a new simulation.
        if self.current_stack == 0:
            self.k = self.k_input.value()

        self.k_input.setEnabled(False)
        self.timer.start(1)
        self.status.setText("Building stacks...")

        # Speak instructions when starting the simulation
        self.voice.say(
            f"Let's build some blocks! "
            f"Each stack grows by {self.k} blocks. "
            "Watch the robot build the stacks!"
        )


    def pause(self):
        self.timer.stop()
        self.block_timer.stop()

        if hasattr(self, "movement_timer"):
            self.movement_timer.stop()

        self.status.setText("Simulation paused.")


    def reset(self):
        self.timer.stop()
        self.block_timer.stop()

        if hasattr(self, "movement_timer"):
            self.movement_timer.stop()

        self.current_stack = 0
        self.blocks_placed = 0
        self.blocks_target = 0

        self.scene.clear()

        # Remove references to graphics that were deleted.
        if hasattr(self, "robot_group"):
            del self.robot_group

        if hasattr(self, "robot_items"):
            del self.robot_items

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
            self.robot_group.setZValue(10)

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


    
    def place_next_block(self):
        if self.blocks_placed >= self.blocks_target:
            self.block_timer.stop()
            return

        block = self.blocks_placed
        block_height = self.current_scale

        top = self.current_baseline - (
            block + 1
        ) * block_height

        self.scene.addRect(
            self.current_left,
            top,
            55,
            block_height,
            QPen(QColor("#1d4ed8")),
            QBrush(QColor("#60a5fa"))
        )

        self.blocks_placed += 1

        self.status.setText(
            f"Stack {self.current_stack}: "
            f"{self.blocks_placed} of "
            f"{self.blocks_target} blocks"
        )

      
        if self.blocks_placed >= self.blocks_target:
            self.block_timer.stop()

            if self.current_stack < 10:
                self.timer.start(650)
            else:
                self.k_input.setEnabled(True)
                self.status.setText(
                    "Great job! All 10 stacks are complete."
                )
                self.voice.say(
                    "Amazing work! You completed all ten stacks!"
                )


    def add_stack(self):
        # Prevent another stack from starting during construction.
        self.timer.stop()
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

        # Prepare the current stack for block-by-block building
        self.current_left = left
        self.current_baseline = baseline
        self.current_scale = scale
        self.blocks_target = y
        self.blocks_placed = 0
        color = QColor("#60a5fa")

                # Build this stack one block at a time.
        self.block_timer.start(100)
        label = self.scene.addText(f"x={x}\ny={y}")
        label.setPos(left, baseline + 8)

        self.scene.setSceneRect(0, 0, 850, 420)

        self.status.setText(
            f"Stack {x}: {y} blocks"
        )

       
            
