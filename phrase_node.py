from PyQt5.QtCore import Qt
from PyQt5.QtGui import QBrush, QColor, QFont
from PyQt5.QtWidgets import (
    QGraphicsRectItem,
    QGraphicsSimpleTextItem,
    QGraphicsItem
)


class PhraseNode(QGraphicsRectItem):

    WIDTH = 180
    HEIGHT = 60

    def __init__(self, phrase_id, text):
        super().__init__(0, 0, self.WIDTH, self.HEIGHT)

        self.phrase_id = phrase_id
        self.text = text
        self.children = []

        # Permitir mover y seleccionar
        self.setFlag(QGraphicsItem.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.ItemIsSelectable, True)

        # Colores
        self.setBrush(QBrush(QColor("#E8E8E8")))
        self.setPen(QColor("#444444"))

        # Texto
        self.label = QGraphicsSimpleTextItem(text, self)
        self.label.setFont(QFont("Segoe UI", 10))

        self.center_text()


    def center_text(self):

        rect = self.rect()
        text_rect = self.label.boundingRect()

        x = (rect.width() - text_rect.width()) / 2
        y = (rect.height() - text_rect.height()) / 2

        self.label.setPos(x, y)

    def paint(self, painter, option, widget):

        if self.isSelected():
            self.setBrush(QBrush(QColor("#8BC8FF")))
        else:
            self.setBrush(QBrush(QColor("#E8E8E8")))

        super().paint(painter, option, widget)

