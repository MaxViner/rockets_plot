import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QSizePolicy
)
from PyQt6.QtGui import (
    QPainter, QPen, QColor, QFont, QBrush
)
from PyQt6.QtCore import (
    Qt, QRect, QPointF, QSizeF
)

class PlotWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 200) # Минимальный размер виджета
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.azimuth_data: list[float] = []
        self.range_data: list[float] = []

        # Настройки графика
        self.axis_color = QColor(Qt.GlobalColor.gray)
        self.label_color = QColor(Qt.GlobalColor.black)
        self.point_color = QColor(Qt.GlobalColor.blue)
        self.grid_color = QColor(Qt.GlobalColor.lightGray)
        self.background_color = QColor(Qt.GlobalColor.white)

        self.axis_pen = QPen(self.axis_color)
        self.axis_pen.setWidth(2)

        self.grid_pen = QPen(self.grid_color)
        self.grid_pen.setStyle(Qt.PenStyle.DotLine) # Пунктирная линия для сетки
        self.grid_pen.setWidth(1)

        self.point_brush = QBrush(self.point_color)
        self.point_pen = QPen(self.point_color) # Перо для контура точек
        self.point_pen.setWidth(1)

        self.label_font = QFont("Arial", 10)
        self.title_font = QFont("Arial", 12, QFont.Weight.Bold)

        self.title = "Данные запуска"
        self.xlabel = "Азимут"
        self.ylabel = "Дальность"

        # Диапазоны данных (можно будет сделать динамическими)
        self.azimuth_range = (0, 360) # Пример: 0-360 градусов
        self.range_range = (0, 1000) # Пример: 0-1000 единиц дальности

        # Отступы для осей и меток
        self.padding = QRect(60, 50, 40, 40) # Left, Top, Right, Bottom

    def set_data(self, azimuth_data: list[float], range_data: list[float]):
        if len(azimuth_data) == len(range_data):
            self.azimuth_data = azimuth_data
            self.range_data = range_data
            # Если данные были обновлены, нужно перерисовать виджет
            self.update()
        else:
            print("Ошибка: Количество значений азимута и дальности не совпадает.")
            self.clear_data() # Очистить, если данные некорректны

    def clear_data(self):
        self.azimuth_data = []
        self.range_data = []
        self.update() # Перерисовать пустой график

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing) # сглаживание

        # Определяем область для рисования графика (исключая отступы)
        plot_area = self.rect().adjusted(
            self.padding.left(),
            self.padding.top(),
            -self.padding.right(),
            -self.padding.bottom()
        )

        # 1. Заливка фона
        painter.fillRect(self.rect(), self.background_color)

        # 2. Рисуем рамку графика
        painter.setPen(self.axis_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush) # Без заливки
        painter.drawRect(plot_area)

        # 3. Рисуем оси X и Y
        # Ось Y
        y_axis_pos = QPointF(plot_area.left(), plot_area.top())
        painter.drawLine(y_axis_pos, QPointF(plot_area.left(), plot_area.bottom()))
        # Ось X
        x_axis_pos = QPointF(plot_area.left(), plot_area.bottom())
        painter.drawLine(x_axis_pos, QPointF(plot_area.right(), plot_area.bottom()))

        # 4. Рисуем метки осей и заголовок
        painter.setFont(self.label_font)
        painter.setPen(self.label_color)

        # Заголовок
        title_rect = QRect(0, 0, self.width(), self.padding.top())
        painter.setFont(self.title_font)
        painter.drawText(title_rect, Qt.AlignmentFlag.AlignCenter, self.title)

        # Метка оси Y
        y_label_rect = QRect(0, plot_area.top(), self.padding.left(), plot_area.height())
        painter.save() # Сохраняем состояние QPainter
        painter.translate(y_label_rect.left(), y_label_rect.top() + y_label_rect.height() / 2)
        painter.rotate(-90) # Поворачиваем текст на -90 градусов
        painter.drawText(QPointF(0, 0), self.ylabel)
        painter.restore() # Восстанавливаем состояние QPainter

        # Метка оси X
        x_label_rect = QRect(plot_area.left(), plot_area.bottom() + self.padding.bottom() - self.padding.top(), plot_area.width(), self.padding.bottom())
        painter.drawText(x_label_rect, Qt.AlignmentFlag.AlignCenter, self.xlabel)


        # 5. Рисуем сетку и метки на осях (упрощенно)
        painter.setFont(self.label_font)
        painter.setPen(self.grid_pen)

        # Метки и сетка оси Y
        num_y_ticks = 5 # Количество делений на оси Y
        y_step = (self.range_range[1] - self.range_range[0]) / num_y_ticks
        for i in range(num_y_ticks + 1):
            value = self.range_range[0] + i * y_step
            # Вычисляем позицию пикселя для этого значения
            # y_pixel = plot_area.bottom() - (value - self.range_range[0]) / (self.range_range[1] - self.range_range[0]) * plot_area.height()
            # Более точный расчет:
            y_pixel = plot_area.bottom() - (value - self.range_range[0]) * (plot_area.height() / (self.range_range[1] - self.range_range[0]))

            # Рисуем горизонтальную линию сетки
            painter.drawLine(QPointF(plot_area.left(), y_pixel), QPointF(plot_area.right(), y_pixel))

            # Рисуем метку
            label_rect = QRect(0, int(y_pixel - 10), self.padding.left(), 20) # 10 вверх, 10 вниз от линии
            painter.drawText(label_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, f"{value:.0f}")

        # Метки и сетка оси X
        num_x_ticks = 8 # Количество делений на оси X
        x_step = (self.azimuth_range[1] - self.azimuth_range[0]) / num_x_ticks
        for i in range(num_x_ticks + 1):
            value = self.azimuth_range[0] + i * x_step
            # Вычисляем позицию пикселя
            x_pixel = plot_area.left() + (value - self.azimuth_range[0]) * (plot_area.width() / (self.azimuth_range[1] - self.azimuth_range[0]))

            # Рисуем вертикальную линию сетки
            painter.drawLine(QPointF(x_pixel, plot_area.top()), QPointF(x_pixel, plot_area.bottom()))

            # Рисуем метку
            label_rect = QRect(int(x_pixel - 50), plot_area.bottom(), 100, self.padding.bottom()) # Ширина 100 для центрирования
            painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop, f"{value:.0f}")


        # 6. Рисуем точки данных
        if self.azimuth_data and self.range_data:
            painter.setPen(self.point_pen)
            painter.setBrush(self.point_brush)
            point_size = 8 # Размер точки в пикселях

            for az, r in zip(self.azimuth_data, self.range_data):
                # Преобразуем данные в координаты пикселей
                # Убедимся, что данные в пределах допустимых диапазонов
                if self.azimuth_range[0] <= az <= self.azimuth_range[1] and \
                   self.range_range[0] <= r <= self.range_range[1]:

                    # X координата:
                    # (az - min_az) / (max_az - min_az)  -> нормализованное значение от 0 до 1
                    # * plot_area.width() -> масштабируем до ширины области графика
                    # + plot_area.left() -> смещаем на начало области графика
                    x_pixel = plot_area.left() + (az - self.azimuth_range[0]) * (plot_area.width() / (self.azimuth_range[1] - self.azimuth_range[0]))

                    # Y координата:
                    # (r - min_r) / (max_r - min_r) -> нормализованное значение от 0 до 1
                    # * plot_area.height() -> масштабируем до высоты области графика
                    # plot_area.bottom() - ... -> инвертируем, так как Y увеличивается вниз в пикселях
                    y_pixel = plot_area.bottom() - (r - self.range_range[0]) * (plot_area.height() / (self.range_range[1] - self.range_range[0]))

                    # Рисуем точку (эллипс или круг)
                    painter.drawEllipse(QPointF(x_pixel, y_pixel), point_size / 2, point_size / 2)
                else:
                    print(f"Предупреждение: Точка ({az}, {r}) вне допустимых диапазонов.")