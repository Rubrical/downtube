from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QTextEdit, QDialogButtonBox, QHBoxLayout
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QPixmap

class PreviewDialog(QDialog):
    def __init__(self, parent, info, image_pixmap=None):
        super().__init__(parent)
        self.setWindowTitle("Confirmar Download")
        self.setMinimumSize(500, 400)
        
        layout = QVBoxLayout(self)

        # Title
        title_lbl = QLabel(info.get('title'))
        title_lbl.setWordWrap(True)
        title_lbl.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_lbl)

        # Thumbnail
        if image_pixmap:
            img_lbl = QLabel()
            img_lbl.setPixmap(image_pixmap.scaled(480, 270, Qt.AspectRatioMode.KeepAspectRatio))
            img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(img_lbl)
        
        # Duration
        dur = info.get('duration')
        if dur:
            layout.addWidget(QLabel(f"Duração: {dur}s"))

        # Description
        desc_box = QTextEdit()
        desc_box.setPlainText(info.get('description', ''))
        desc_box.setReadOnly(True)
        layout.addWidget(desc_box)

        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
