import json
from PyQt6.QtWidgets import QMessageBox

class Storage:
    def __init__(self):
        pass

    def save_data(self, data_to_save: dict, file_path: str):
        """
        Сохраняет данные в указанный JSON файл.
        :param data_to_save: Словарь с данными для сохранения.
        :param file_path: Путь к файлу для сохранения.
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data_to_save, f, ensure_ascii=False, indent=4)
            # Сообщение об успехе лучше выводить в вызывающем классе (MainWindow),
            # чтобы сохранить контекст GUI.
        except Exception as e:
            # Перебрасываем исключение, чтобы MainWindow мог его обработать
            raise e

    def load_data(self, file_path: str) -> dict:
        """
        Загружает данные из указанного JSON файла.
        :param file_path: Путь к файлу для загрузки.
        :return: Словарь с загруженными данными.
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                loaded_data = json.load(f)
            return loaded_data
        except FileNotFoundError:
            raise FileNotFoundError("Файл не найден.")
        except json.JSONDecodeError:
            raise json.JSONDecodeError("Некорректный формат JSON файла.", "", 0)
        except Exception as e:
            raise e
