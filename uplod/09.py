import sys
import random
import json
import urllib.request

from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout,
    QRadioButton, QButtonGroup, QComboBox, QProgressBar, QScrollArea
)
from PyQt6.QtGui import (
    QPalette, QLinearGradient, QColor, QBrush, QFont, QPixmap
)
from PyQt6.QtCore import Qt, QTimer

# ----------------------------
# Load quiz data from GitHub
# ----------------------------
def fetch_quiz_data():
    url = "https://raw.githubusercontent.com/code-ai4543/quiz-data/refs/heads/main/quiz%20data.json"
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            data = response.read().decode()
            return json.loads(data)
    except Exception as e:
        print("⚠️ Failed to fetch quiz data:", e)
        return {}

# ----------------------------
# Main App
# ----------------------------
class QuizApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Futuristic Quiz")
        self.setFixedSize(800, 600)
        self.setFont(QFont("Segoe UI", 12))

        self.knowledge_base = fetch_quiz_data()
        self.topic = "Space"
        self.mode = "Normal"
        self.questions = []
        self.index = 0
        self.score = 0
        self.timer = None
        self.time_left = 0

        self.scroll = QScrollArea(self)
        self.scroll.setWidgetResizable(True)

        self.container = QWidget()
        self.layout = QVBoxLayout(self.container)

        self.scroll.setWidget(self.container)

        main_layout = QVBoxLayout(self)
        main_layout.addWidget(self.scroll)
        self.setLayout(main_layout)

        self.set_gradient_background()
        self.build_menu()

    def button_style(self):
        return (
            "QPushButton {"
            "background-color: #003366;"
            "color: #00ccff;"
            "border: 2px solid #00ccff;"
            "border-radius: 8px;"
            "padding: 8px 16px;"
            "font-weight: bold;"
            "}"
            "QPushButton:hover {"
            "background-color: #005599;"
            "border-color: #00ffff;"
            "color: #00ffff;"
            "}"
        )

    def radio_style(self):
        return (
            "QRadioButton {"
            "color: white;"
            "padding: 4px;"
            "border: 1px solid transparent;"
            "border-radius: 4px;"
            "}"
            "QRadioButton:hover {"
            "border: 1px solid #00ffff;"
            "background-color: #002244;"
            "}"
        )

    def set_gradient_background(self):
        palette = QPalette()
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0.0, QColor("#000428"))
        gradient.setColorAt(1.0, QColor("#004e92"))
        palette.setBrush(QPalette.ColorRole.Window, QBrush(gradient))
        self.setPalette(palette)

    def set_mad_smile_background(self):
        bg = QLabel(self)
        pixmap = QPixmap("mad_smile.png")
        bg.setPixmap(pixmap.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatioByExpanding))
        bg.setGeometry(0, 0, self.width(), self.height())
        bg.lower()
        bg.show()

    def clear_layout(self):
        while self.layout.count():
            child = self.layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

    def build_menu(self):
        self.clear_layout()

        title = QLabel("🚀 Futuristic Quiz")
        title.setStyleSheet("color: #00ccff; font-size: 24px; font-weight: bold;")
        self.layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)

        topic_label = QLabel("Choose a topic:")
        topic_label.setStyleSheet("color: white;")
        self.layout.addWidget(topic_label, alignment=Qt.AlignmentFlag.AlignCenter)

        self.topic_selector = QComboBox()
        self.topic_selector.addItems(self.knowledge_base.keys())
        self.layout.addWidget(self.topic_selector, alignment=Qt.AlignmentFlag.AlignCenter)

        mode_label = QLabel("Select mode:")
        mode_label.setStyleSheet("color: white;")
        self.layout.addWidget(mode_label, alignment=Qt.AlignmentFlag.AlignCenter)

        self.mode_selector = QComboBox()
        self.mode_selector.addItems(["Normal", "Hard"])
        self.layout.addWidget(self.mode_selector, alignment=Qt.AlignmentFlag.AlignCenter)

        start_btn = QPushButton("Start Quiz")
        start_btn.setStyleSheet(self.button_style())
        start_btn.clicked.connect(self.start_quiz)
        self.layout.addWidget(start_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def start_quiz(self):
        self.topic = self.topic_selector.currentText()
        self.mode = self.mode_selector.currentText()
        self.questions = self.knowledge_base[self.topic][:]
        random.shuffle(self.questions)
        self.index = 0
        self.score = 0
        self.show_question()

    def show_question(self):
        self.clear_layout()

        if self.index >= len(self.questions):
            self.show_results()
            return

        if self.mode == "Hard":
            self.set_mad_smile_background()

        qd = self.questions[self.index]
        question = QLabel(f"Q{self.index+1}: {qd['q']}")
        question.setStyleSheet("color: #00ccff; font-size: 18px; font-weight: bold;")
        self.layout.addWidget(question)

        self.button_group = QButtonGroup()
        opts = qd["options"][:]
        random.shuffle(opts)

        for opt in opts:
            rb = QRadioButton(opt)
            rb.setStyleSheet(self.radio_style())
            self.button_group.addButton(rb)
            self.layout.addWidget(rb)

        if self.mode == "Hard":
            self.time_left = 15
            self.timer_label = QLabel(f"⏱️ Time left: {self.time_left}s")
            self.timer_label.setStyleSheet("color: red; font-weight: bold;")
            self.layout.addWidget(self.timer_label)

            self.timer = QTimer()
            self.timer.timeout.connect(self.update_timer)
            self.timer.start(1000)

        self.progress = QProgressBar()
        self.progress.setMaximum(len(self.questions))
        self.progress.setValue(self.index)
        color = "red" if self.mode == "Hard" else "#00ccff"
        self.progress.setStyleSheet(f"QProgressBar::chunk {{ background-color: {color}; }}")
        self.layout.addWidget(self.progress)

        submit_btn = QPushButton("Submit")
        submit_btn.setStyleSheet(self.button_style())
        submit_btn.clicked.connect(lambda: self.check_answer(qd))
        self.layout.addWidget(submit_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def update_timer(self):
        self.time_left -= 1
        self.timer_label.setText(f"⏱️ Time left: {self.time_left}s")
        if self.time_left <= 0:
            self.timer.stop()
            self.check_answer(self.questions[self.index], timed_out=True)

    def check_answer(self, qd, timed_out=False):
        if self.timer:
            self.timer.stop()

        selected = self.button_group.checkedButton()
        choice = selected.text() if selected else None
        correct = qd["answer"]

        for btn in self.button_group.buttons():
            if btn.text() == correct:
                btn.setStyleSheet("color: #00ff99; font-weight: bold;")
            elif btn.text() == choice:
                btn.setStyleSheet("color: #ff4444; font-weight: bold;")

        if choice == correct:
            self.score += 1

        next_btn = QPushButton("Next")
        next_btn.setStyleSheet(self.button_style())
        next_btn.clicked.connect(self.next_question)
        self.layout.addWidget(next_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def next_question(self):
        self.index += 1
        self.show_question()

    def show_results(self):
        self.clear_layout()

        result = QLabel(f"🎉 Score: {self.score}/{len(self.questions)}")
        result.setStyleSheet("color: #00ffcc; font-size: 20px; font-weight: bold;")
        self.layout.addWidget(result, alignment=Qt.AlignmentFlag.AlignCenter)

        replay_btn = QPushButton("Play Again")
        replay_btn.setStyleSheet(self.button_style())
        replay_btn.clicked.connect(self.start_quiz)
        self.layout.addWidget(replay_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        home_btn = QPushButton("Home")
        home_btn.setStyleSheet(self.button_style())
        home_btn.clicked.connect(self.build_menu)
        self.layout.addWidget(home_btn, alignment=Qt.AlignmentFlag.AlignCenter)

# ----------------------------
# Entry Point
# ----------------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QuizApp()
    window.show()
    sys.exit(app.exec())







