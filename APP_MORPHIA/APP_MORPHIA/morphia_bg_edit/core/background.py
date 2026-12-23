
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QRadialGradient, QLinearGradient, QPen, QPainterPath
from PySide6.QtWidgets import QWidget

class NebulaBackground(QWidget):
    """Decorative neon atmosphere painted behind MORPHIA pages."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = self.rect()
        p.fillRect(r, QColor("#0B0919"))
        glows = [
            (0.02, 0.03, 470, QColor(125, 54, 210, 72)),
            (0.98, 0.05, 430, QColor(43, 115, 220, 58)),
            (0.78, 0.98, 560, QColor(148, 48, 208, 55)),
            (0.18, 0.92, 390, QColor(45, 92, 190, 42)),
        ]
        for x, y, radius, color in glows:
            g = QRadialGradient(r.width()*x, r.height()*y, radius)
            g.setColorAt(0, color)
            color.setAlpha(0)
            g.setColorAt(1, color)
            p.fillRect(r, g)
        # Flowing violet/cyan light ribbons, subtle enough for readable content.
        for i in range(5):
            y = r.height() * (0.10 + i * 0.205)
            path = QPainterPath()
            path.moveTo(-30, y)
            path.cubicTo(r.width()*.20, y-95, r.width()*.37, y+90, r.width()*.56, y-12)
            path.cubicTo(r.width()*.76, y-110, r.width()*.88, y+65, r.width()+30, y-30)
            p.setPen(QPen(QColor(153, 111, 255, 17 + i*3), 1.3))
            p.drawPath(path)
        # Small, low-contrast stars.
        import random
        random.seed(21)
        p.setPen(Qt.NoPen)
        for _ in range(100):
            x = random.randrange(max(1, r.width()))
            y = random.randrange(max(1, r.height()))
            p.setBrush(QColor(205, 184, 255, random.randrange(22, 75)))
            p.drawEllipse(x, y, 2, 2)
