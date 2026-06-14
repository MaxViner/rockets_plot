from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QLabel, QSizePolicy, QPushButton, QHBoxLayout, QScrollArea
)
from PyQt6.QtCore import Qt, QSize

class TabContentWidget(QWidget):
    def __init__(self, tab_title: str = "Новое окно", parent=None):
        super().__init__(parent)
        self.tab_title = tab_title
        self.tables = []  # Список для хранения виджетов таблиц
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)

        # Заголовок для вкладки
        self.title_label = QLabel(f"<b>{self.tab_title}</b>")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.title_label)

        # Кнопка для добавления новой таблицы в текущую вкладку
        self.add_table_button = QPushButton("Добавить новую таблицу")
        self.add_table_button.clicked.connect(self.add_new_table_with_index) # Изменен метод вызова
        self.add_table_button.setFixedSize(200, 30)
        main_layout.addWidget(self.add_table_button, alignment=Qt.AlignmentFlag.AlignCenter)

        # Область прокрутки для размещения таблиц
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area_widget_content = QWidget()
        self.tables_layout = QVBoxLayout(self.scroll_area_widget_content)
        self.tables_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll_area.setWidget(self.scroll_area_widget_content)

        main_layout.addWidget(self.scroll_area)

        # Устанавливаем политики размера, чтобы виджет растягивался
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # Добавляем начальную таблицу при создании виджета
        self.add_new_table() # Теперь будет вызвана с индексом 1

    def add_new_table_with_index(self):
        """Вызывает add_new_table с правильным индексом залпа."""
        self.add_new_table(f"Залп {len(self.tables) + 1}")

    def add_new_table(self, table_title: str = "Залп 1"):
        """Создает и добавляет новую таблицу в текущую вкладку."""
        table_container = QWidget()
        table_layout = QVBoxLayout(table_container)

        table_title_label = QLabel(f"<b>{table_title}</b>")
        table_title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        table_layout.addWidget(table_title_label)

        table_widget = QTableWidget()
        table_widget.setColumnCount(2)
        table_widget.setHorizontalHeaderLabels(["Азимут", "Дальность"])
        table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table_layout.addWidget(table_widget)

        # Кнопка для добавления строки в эту конкретную таблицу
        add_row_button = QPushButton("Добавить строку")
        add_row_button.clicked.connect(lambda: self.add_row_to_table(table_widget))
        add_row_button.setFixedSize(150, 25)
        table_layout.addWidget(add_row_button, alignment=Qt.AlignmentFlag.AlignCenter)

        # Устанавливаем минимальную высоту для контейнера таблицы
        table_container.setMinimumHeight(300) # Примерное значение, можно подстроить

        self.tables_layout.addWidget(table_container)
        self.tables.append({
            "widget": table_widget,
            "title_label": table_title_label,
            "container": table_container
        })

    def add_row_to_table(self, table_widget: QTableWidget, col1_data: str = "", col2_data: str = ""):
        """Добавляет новую строку в указанную таблицу."""
        row_position = table_widget.rowCount()
        table_widget.insertRow(row_position)
        table_widget.setItem(row_position, 0, QTableWidgetItem(col1_data))
        table_widget.setItem(row_position, 1, QTableWidgetItem(col2_data))

    def get_all_tables_data(self) -> list[dict[str, list[list[str]]]]:
        """Возвращает данные из всех таблиц в виде списка словарей."""
        all_tables_data = []
        for table_info in self.tables:
            table_widget = table_info["widget"]
            table_title = table_info["title_label"].text()
            data = []
            for row in range(table_widget.rowCount()):
                row_data = []
                for col in range(table_widget.columnCount()):
                    item = table_widget.item(row, col)
                    row_data.append(item.text() if item else "")
                data.append(row_data)
            all_tables_data.append({"title": table_title, "data": data})
        return all_tables_data

    def set_tab_title(self, title: str):
        """Устанавливает заголовок вкладки."""
        self.tab_title = title