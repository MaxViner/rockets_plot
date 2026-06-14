import sys
import json
from PyQt6.QtWidgets import (
    QMainWindow, QTabWidget, QWidget, QVBoxLayout,
    QPushButton, QHBoxLayout, QMessageBox, QLineEdit, QLabel, QInputDialog, QFileDialog, QTableWidgetItem, QTableWidget,
    QSplitter, QSizePolicy
)
from PyQt6.QtCore import Qt, QSize

from Layouts.plot_widget import PlotWidget
# Импортируем наш виджет содержимого вкладки
from Layouts.shot_table_widget import TabContentWidget

# !!! ЗАМЕНИТЕ ЭТОТ ИМПОРТ НА ВАШ СОБСТВЕННЫЙ PlotWidget !!!
# Если plot_widget.py в той же папке:

from storage.data_storage import Storage


# Если plot_widget.py в папке Layouts:
# from Layouts.plot_widget import PlotWidget


# Если вы решили использовать DataService, импортируйте его здесь
# from services.data_service import DataService

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Интерфейс с окнами-вкладками")
        self.setGeometry(100, 100, 1200, 700)  # Немного увеличил размер окна для двух колонок

        # Инициализация класса Storage
        self.storage = Storage()
        # Если используете DataService:
        # self.data_service = DataService()

        # Создаем главный виджет и макет для него
        main_widget = QWidget()
        self.main_layout = QVBoxLayout(main_widget)
        self.setCentralWidget(main_widget)

        # --- Верхняя панель с кнопками управления ---
        control_buttons_layout = QHBoxLayout()

        self.add_tab_button = QPushButton("Добавить окно")
        self.add_tab_button.setFixedSize(150, 40)
        self.add_tab_button.clicked.connect(self.ask_for_tab_title_and_add_tab)
        control_buttons_layout.addWidget(self.add_tab_button)

        self.save_button = QPushButton("Сохранить")
        self.save_button.setFixedSize(150, 40)
        self.save_button.clicked.connect(self.save_data)
        control_buttons_layout.addWidget(self.save_button)

        self.load_button = QPushButton("Загрузить")
        self.load_button.setFixedSize(150, 40)
        self.load_button.clicked.connect(self.load_data)
        control_buttons_layout.addWidget(self.load_button)

        # Добавляем растяжимый элемент до макета кнопок, чтобы он был по центру
        self.main_layout.addStretch()
        self.main_layout.addLayout(control_buttons_layout)
        # Добавляем растяжимый элемент после макета кнопок
        self.main_layout.addStretch()

        # --- Разделитель для двух областей: таблицы и график ---
        self.splitter = QSplitter(Qt.Orientation.Horizontal)  # Горизонтальный разделитель

        # --- Левая область: QTabWidget ---
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self.close_tab)
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        # Устанавливаем минимальную ширину для области вкладок, чтобы она не сжималась слишком сильно
        self.tab_widget.setMinimumWidth(400)
        self.tab_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.splitter.addWidget(self.tab_widget)

        # --- Правая область: ВАШ PlotWidget ---
        self.plot_widget_area = PlotWidget()  # Создаем экземпляр вашего PlotWidget
        # Устанавливаем минимальную ширину для области графика
        self.plot_widget_area.setMinimumWidth(400)
        self.plot_widget_area.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.splitter.addWidget(self.plot_widget_area)

        # Устанавливаем начальное соотношение сторон разделителя (например, 60% для таблиц, 40% для графика)
        # Это значение можно настроить
        self.splitter.setSizes([800, 400])

        self.main_layout.addWidget(self.splitter)  # Добавляем разделитель в главный макет

        # Добавляем стартовую вкладку
        self.add_new_tab("Стартовое окно")

    def ask_for_tab_title_and_add_tab(self):
        """Запрашивает у пользователя название новой вкладки и добавляет её."""
        text, ok = QInputDialog.getText(self, "Название вкладки", "Введите название для нового окна:")
        if ok and text:
            self.add_new_tab(text)

    def add_new_tab(self, tab_title: str = "Новое окно"):
        """Добавляет новую вкладку с виджетом содержимого."""
        tab_content = TabContentWidget(tab_title)
        # Подключаем сигнал обновления данных из таблицы к обновлению графика
        for table_data in tab_content.tables:
            # !!! ВАЖНО: Убедитесь, что сигнал itemChanged в TabContentWidget
            # вызывает этот слот (self.update_plot_from_tab)
            table_data["widget"].itemChanged.connect(self.update_plot_from_tab)

        index = self.tab_widget.addTab(tab_content, tab_title)
        self.tab_widget.setCurrentIndex(index)
        # При добавлении новой вкладки, обновляем график на основе ее данных
        self.update_plot_from_current_tab()
        return tab_content

    def close_tab(self, index: int):
        """Обрабатывает закрытие вкладки."""
        widget = self.tab_widget.widget(index)
        if widget:
            reply = QMessageBox.question(self, 'Закрытие вкладки',
                                         f"Вы уверены, что хотите закрыть вкладку '{self.tab_widget.tabText(index)}'?",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                         QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                self.tab_widget.removeTab(index)
                # После закрытия вкладки, обновляем график, если есть другие вкладки
                if self.tab_widget.count() > 0:
                    self.update_plot_from_current_tab()
                else:
                    self.plot_widget_area.clear_data()  # Очищаем график, если вкладок не осталось

    def on_tab_changed(self, index):
        """Обработчик смены активной вкладки."""
        if index >= 0:
            print(f"Активная вкладка: {self.tab_widget.tabText(index)}")
            self.update_plot_from_current_tab()  # Обновляем график при смене вкладки

    def get_all_tabs_data(self) -> dict[str, list[dict[str, list[list[str]]]]]:
        """Возвращает данные из всех вкладок."""
        all_data = {}
        for i in range(self.tab_widget.count()):
            widget = self.tab_widget.widget(i)
            if isinstance(widget, TabContentWidget):
                all_data[self.tab_widget.tabText(i)] = widget.get_all_tables_data()
        return all_data

    def save_data(self):
        """Сохраняет все данные в JSON файл, используя класс Storage."""
        file_path, _ = QFileDialog.getSaveFileName(self, "Сохранить данные", "", "JSON Files (*.json)")
        if not file_path:
            return

        data_to_save = self.get_all_tabs_data()

        try:
            self.storage.save_data(data_to_save, file_path)
            QMessageBox.information(self, "Сохранение", "Данные успешно сохранены!")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка сохранения", f"Не удалось сохранить данные: {e}")

    def load_data(self):
        """Загружает данные из JSON файла и перестраивает интерфейс, используя класс Storage."""
        file_path, _ = QFileDialog.getOpenFileName(self, "Загрузить данные", "", "JSON Files (*.json)")
        if not file_path:
            return

        try:
            loaded_data = self.storage.load_data(file_path)
        except FileNotFoundError:
            QMessageBox.critical(self, "Ошибка загрузки", "Файл не найден.")
            return
        except json.JSONDecodeError:
            QMessageBox.critical(self, "Ошибка загрузки", "Некорректный формат JSON файла.")
            return
        except Exception as e:
            QMessageBox.critical(self, "Ошибка загрузки", f"Не удалось загрузить данные: {e}")
            return

        # Очищаем текущие вкладки
        while self.tab_widget.count() > 0:
            self.tab_widget.removeTab(0)

        # Создаем новые вкладки и таблицы из загруженных данных
        for tab_title, tables_data in loaded_data.items():
            new_tab_widget = self.add_new_tab(tab_title)  # Создаем новую вкладку

            # Добавляем таблицы в новую вкладку
            for table_info in tables_data:
                table_title_for_loading = table_info.get("title", "Залп")

                found_existing_table_widget = None
                for table_data in new_tab_widget.tables:
                    if table_data["title_label"].text() == table_title_for_loading:
                        found_existing_table_widget = table_data["widget"]
                        break

                if found_existing_table_widget:
                    # Если такая таблица уже есть, очищаем её и заполняем данными
                    found_existing_table_widget.setRowCount(0)  # Очищаем строки
                    self.populate_table(found_existing_table_widget, table_info["data"])
                else:
                    # Если такой таблицы нет, создаем новую
                    new_tab_widget.add_new_table(table_title_for_loading)
                    # Заполняем последнюю добавленную таблицу
                    last_added_table_widget = new_tab_widget.tables[-1]["widget"]
                    self.populate_table(last_added_table_widget, table_info["data"])

        QMessageBox.information(self, "Загрузка", "Данные успешно загружены!")
        # После загрузки данных, обновляем график
        self.update_plot_from_current_tab()

    def populate_table(self, table_widget: QTableWidget, data: list[list[str]]):
        """Заполняет указанную таблицу данными."""
        table_widget.setRowCount(len(data))
        for row_index, row_data in enumerate(data):
            for col_index, cell_data in enumerate(row_data):
                if col_index < table_widget.columnCount():  # Проверяем, чтобы не выйти за пределы колонок
                    table_widget.setItem(row_index, col_index, QTableWidgetItem(cell_data))

    def update_plot_from_current_tab(self):
        """Собирает данные из текущей активной вкладки и обновляет график."""
        current_tab_widget = self.tab_widget.currentWidget()
        if isinstance(current_tab_widget, TabContentWidget):
            all_tables_data = current_tab_widget.get_all_tables_data()

            combined_azimuth = []
            combined_range = []

            for table_info in all_tables_data:
                for row_data in table_info["data"]:
                    try:
                        # Проверяем, что row_data не пустой и имеет достаточно элементов
                        if row_data and len(row_data) > 1:
                            azimuth_str = row_data[0]
                            range_str = row_data[1]

                            azimuth = float(azimuth_str) if azimuth_str else 0.0
                            range_val = float(range_str) if range_str else 0.0

                            # Проверка на NaN и бесконечность (если они могут появиться)
                            # Для вашего PlotWidget, который рисует сам, эти проверки могут быть излишними,
                            # если вы уверены, что данные всегда корректны.
                            # Если же ваш PlotWidget их не обрабатывает, лучше проверять здесь.
                            # if not (math.isnan(azimuth) or math.isinf(azimuth) or
                            #         math.isnan(range_val) or math.isinf(range_val)):
                            combined_azimuth.append(azimuth)
                            combined_range.append(range_val)
                        else:
                            print(f"Предупреждение: Пропущена строка с некорректным форматом: {row_data}")

                    except (ValueError, IndexError) as e:
                        print(f"Предупреждение: Пропущена строка с некорректными данными: {row_data}. Ошибка: {e}")
                        continue

            if combined_azimuth and combined_range:
                self.plot_widget_area.set_data(combined_azimuth, combined_range) # <-- Используем set_data
            else:
                print("Нет корректных данных для отрисовки графика.")
                self.plot_widget_area.clear_data()  # Очищаем, если нет данных
        else:
            self.plot_widget_area.clear_data() # Очищаем, если текущий виджет не TabContentWidget

    # Этот метод, вероятно, вам не нужен, если вы уже подключили itemChanged к update_plot_from_current_tab
    # Но если он есть, убедитесь, что он тоже использует set_data/clear_data
    def update_plot_from_tab(self, item: QTableWidgetItem):
        """
        Слот, который вызывается при изменении ячейки в таблице.
        Обновляет график, если измененная ячейка находится в активной вкладке.
        """
        table_widget = item.tableWidget()

        current_tab_content = None
        for i in range(self.tab_widget.count()):
            widget = self.tab_widget.widget(i)
            if isinstance(widget, TabContentWidget):
                for table_data in widget.tables:
                    if table_data["widget"] == table_widget:
                        current_tab_content = widget
                        break
            if current_tab_content:
                break

        if current_tab_content and self.tab_widget.currentWidget() == current_tab_content:
            self.update_plot_from_current_tab() # Этот метод уже использует set_data/clear_data