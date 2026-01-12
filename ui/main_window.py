import os
from dotenv import load_dotenv

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QFormLayout, QSpinBox, QLabel, QFileDialog, QComboBox, QCheckBox,
    QFrame, QMessageBox
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt

from core.generator import GenAIContentGenerator
from core.templates import TemplateCatalog
from core.ppt_builder import PPTBuilder
from utils.resource import resource_path


class SlideNovaWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Slide Nova")
        self.setMinimumSize(1150, 720)

        # ENV first
        self.check_env_file()

        self.generator = GenAIContentGenerator()
        self.templates = TemplateCatalog(resource_base=resource_path("assets"))
        self.ppt = PPTBuilder()

        self.dark_mode = False
        self.current_font = "Segoe UI"

        self._build_ui()
        self.apply_theme(False)

    # ---------------- ENV ---------------- #
    def check_env_file(self):
        env_path = resource_path(".env")

        if not os.path.exists(env_path):
            with open(env_path, "w") as f:
                f.write("GENAI_API_KEY=\n")

        load_dotenv(env_path)
        api_key = os.getenv("GENAI_API_KEY")

        if not api_key or not api_key.strip():
            msg = QMessageBox(self)
            msg.setWindowTitle("API Key Required")
            msg.setMinimumSize(700, 360)

            text = QLabel(
                "<h2>GENAI API Key required</h2>"
                "<p>Paste your API key below to continue using <b>SlideNova</b>.</p>"
                "<a href='https://aistudio.google.com/app/apikey'>🔗 Get API key</a>"
            )
            text.setOpenExternalLinks(True)

            input_box = QLineEdit()
            input_box.setEchoMode(QLineEdit.EchoMode.Password)
            input_box.setPlaceholderText("Enter API key")
            input_box.setMinimumHeight(40)

            layout = msg.layout()
            layout.addWidget(text, 0, 0, 1, layout.columnCount())
            layout.addWidget(input_box, 1, 0, 1, layout.columnCount())

            msg.setStandardButtons(QMessageBox.StandardButton.Ok)

            if msg.exec() != QMessageBox.StandardButton.Ok or not input_box.text().strip():
                self.close()
                return

            with open(env_path, "w") as f:
                f.write(f"GENAI_API_KEY={input_box.text().strip()}")

            load_dotenv(env_path, override=True)

    # ---------------- UI ---------------- #
    def _build_ui(self):
        main = QWidget()
        self.setCentralWidget(main)
        layout = QVBoxLayout(main)
        layout.setContentsMargins(25, 25, 25, 25)

        self.header = QLabel("Slide Nova")
        self.header.setFont(QFont("Montserrat", 42, QFont.Weight.Bold))
        self.header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.header)

        self.glass = QFrame()
        layout.addWidget(self.glass)

        glass_layout = QHBoxLayout(self.glass)
        glass_layout.setContentsMargins(35, 35, 35, 35)

        # LEFT
        left = QVBoxLayout()
        form = QFormLayout()
        form.setSpacing(22)

        self.topic_input = QLineEdit()
        self.topic_input.setPlaceholderText("Enter presentation topic")
        form.addRow(self._label("Topic"), self.topic_input)

        self.slide_spin = QSpinBox()
        self.slide_spin.setRange(1, 50)
        self.slide_spin.setValue(5)
        form.addRow(self._label("Slides"), self.slide_spin)

        left.addLayout(form)

        left.addWidget(self._label("Template"))
        self.template_combo = QComboBox()
        self.template_combo.addItems(self.templates.list_template_names())
        self.template_combo.currentIndexChanged.connect(self._on_template_change)
        left.addWidget(self.template_combo)

        glass_layout.addLayout(left)

        # RIGHT
        right = QVBoxLayout()
        right.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.preview_title = self._label("Preview")
        right.addWidget(self.preview_title)

        self.preview_label = QLabel("No Preview")
        self.preview_label.setFixedSize(540, 310)
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right.addWidget(self.preview_label)

        glass_layout.addLayout(right)

        # Bottom
        bottom = QHBoxLayout()
        self.dark_chk = QCheckBox("Dark Mode")
        self.dark_chk.stateChanged.connect(lambda s: self.apply_theme(bool(s)))
        bottom.addWidget(self.dark_chk)

        bottom.addStretch()

        self.generate_btn = QPushButton("Generate Presentation")
        self.generate_btn.clicked.connect(self.on_generate)
        bottom.addWidget(self.generate_btn)

        layout.addLayout(bottom)

        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status)

        self._on_template_change()

    # ---------------- Label ---------------- #
    def _label(self, text):
        lbl = QLabel(text)
        lbl.setFont(QFont(self.current_font, 16))
        return lbl

    # ---------------- THEME ---------------- #
    def apply_theme(self, dark):
        self.dark_mode = dark
        self.current_font = "Poppins" if dark else "Segoe UI"

        # Background
        self.setStyleSheet(
            "QMainWindow { background:#141414; }"
            if dark else
            "QMainWindow { background:#f4f7ff; }"
        )

        # Text
        for lbl in self.findChildren(QLabel):
            lbl.setStyleSheet("color:white;" if dark else "color:#222;")
            lbl.setFont(QFont(self.current_font, lbl.font().pointSize()))

        # Inputs
        input_bg = "#000000" if dark else "white"
        input_text = "white" if dark else "#111"
        drop_down_bg = "#FFFFFF" if dark else "#000000"
        border = "#00eaff" if dark else "#3c52ff"

        self.topic_input.setStyleSheet(f"""
            QLineEdit {{
                font-size: 16px;
                padding: 10px;
                border-radius: 10px;
                background: {input_bg};
                color: {input_text};
                border: 2px solid {border};
            }}
        """)

        self.slide_spin.setStyleSheet(f"""
            QSpinBox {{
                font-size: 16px;
                padding: 8px;
                border-radius: 10px;
                background: {input_bg};
                color: {drop_down_bg};
                border: 2px solid {border};
            }}
        """)

        self.template_combo.setStyleSheet(f"""
            QComboBox {{
                font-size: 16px;
                padding: 8px;
                border-radius: 10px;
                background: {input_bg};
                color: {drop_down_bg};
                border: 2px solid {border};
            }}
        
            QComboBox QAbstractItemView {{
            background: {input_bg};          /* dropdown bg */
            color: {drop_down_bg};           /* dropdown text */
            selection-background-color: {border};
            selection-color: white;
            }}
        """)

        # Checkbox
        self.dark_chk.setStyleSheet(f"""
            QCheckBox {{
                font-size: 16px;
                color: {"white" if dark else "#222"};
            }}
            QCheckBox::indicator:checked {{
                background: {border};
            }}
        """)

        # Button
        self.generate_btn.setStyleSheet(f"""
            QPushButton {{
                font-size: 18px;
                padding: 12px 28px;
                border-radius: 16px;
                color: white;
                background: {"#0051ff" if dark else "#6b8cff"};
            }}
            QPushButton:disabled {{
                background: gray;
            }}
        """)

        # Glass
        self.glass.setStyleSheet(
            "QFrame { background: rgba(25,25,25,0.6); border-radius:20px; }"
            if dark else
            "QFrame { background: rgba(255,255,255,0.7); border-radius:20px; }"
        )

        # Status
        self.status.setStyleSheet(
            "color:#00eaff;" if dark else "color:#3c52ff;"
        )

    # ---------------- Preview ---------------- #
    def _on_template_change(self):
        img = self.templates.get_preview_image(self.template_combo.currentText())
        if img and os.path.exists(img):
            pix = QPixmap(img).scaled(
                self.preview_label.width(),
                self.preview_label.height(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.preview_label.setPixmap(pix)
        else:
            self.preview_label.setText("No Preview")
    def show_api_error(self, error_text: str):
        msg = QMessageBox(self)
        msg.setWindowTitle("API Error")
        msg.resize(800, 420)

        text = QLabel(
            "<h2>Generation Failed</h2>"
            "<p>An error occurred while contacting the AI service.</p>"
            "<p><b>You can update your API key below:</b></p>"
            "<a href='https://aistudio.google.com/app/apikey'>🔗 Get API key</a>"
        )
        text.setWordWrap(True)
        text.setMinimumWidth(650)

        error_box = QLineEdit()
        error_box.setText(error_text)
        error_box.setReadOnly(True)
        error_box.setMinimumHeight(40)
        error_box.setMinimumWidth(650)

        api_input = QLineEdit()
        api_input.setPlaceholderText("Paste new API key here")
        api_input.setEchoMode(QLineEdit.EchoMode.Password)
        api_input.setMinimumHeight(40)
        api_input.setMinimumWidth(650)

        layout = msg.layout()
        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(layout.columnCount() - 1, 1)

        layout.addWidget(text, 0, 0, 1, layout.columnCount())
        layout.addWidget(error_box, 1, 0, 1, layout.columnCount())
        layout.addWidget(api_input, 2, 0, 1, layout.columnCount())

        msg.setStandardButtons(QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)

        if msg.exec() == QMessageBox.StandardButton.Ok and api_input.text().strip():
            env_path = resource_path(".env")
            with open(env_path, "w") as f:
                f.write(f"GENAI_API_KEY={api_input.text().strip()}")

            load_dotenv(env_path, override=True)
            QMessageBox.information(self, "Updated", "API key updated. Try again.")

    # ---------------- Generate ---------------- #
    def on_generate(self):
        topic = self.topic_input.text().strip()
        if not topic:
            self.status.setText("⚠ Enter a topic first")
            return

        folder = QFileDialog.getExistingDirectory(self, "Select folder")
        if not folder:
            return

        self.generate_btn.setEnabled(False)
        self.status.setText("✨ Generating presentation...")

        try:
            data = self.generator.generate(topic, self.slide_spin.value())
            tmpl = self.template_combo.currentText()
            info = self.templates.resolve_template(tmpl)

            path = os.path.join(folder, f"{topic.split()[0]}_SlideNova.pptx")
            self.ppt.create_presentation(data, path, info)

            self.status.setText(f"✅ Saved → {path}")
            if os.name == "nt":
                os.startfile(path)

        except Exception as e:
            self.show_api_error(str(e))

        finally:
            self.generate_btn.setEnabled(True)
