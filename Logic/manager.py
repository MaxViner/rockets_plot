import json
from typing import List, Dict, Any

class RocketDataManager:
    def __init__(self):
        self.salvos = []  # Список залпов, каждый залп - словарь
        self.current_salvo_id = 0

    def add_salvo(self, launch_course: float, meteo_data: Dict[str, Any], launch_params: Dict[str, Any]) -> int:
        """
        Добавляет новый залп.
        Возвращает ID нового залпа.
        """
        salvo_id = self.current_salvo_id
        self.salvos.append({
            "id": salvo_id,
            "launch_course": launch_course,
            "meteo_data": meteo_data,
            "launch_params": launch_params,
            "rockets": []  # Список ракет в этом залпе
        })
        self.current_salvo_id += 1
        return salvo_id

    def add_rocket_to_salvo(self, salvo_id: int, azimuth: float, range_val: float) -> bool:
        """
        Добавляет ракету в указанный залп.
        Возвращает True, если успешно, False в противном случае.
        """
        for salvo in self.salvos:
            if salvo["id"] == salvo_id:
                salvo["rockets"].append({
                    "azimuth": azimuth,
                    "range": range_val,
                    "coordinates": None  # Координаты будут рассчитаны позже
                })
                return True
        return False

    def get_salvo(self, salvo_id: int) -> Dict[str, Any] | None:
        """
        Возвращает данные залпа по его ID.
        """
        for salvo in self.salvos:
            if salvo["id"] == salvo_id:
                return salvo
        return None

    def get_all_salvos(self) -> List[Dict[str, Any]]:
        """
        Возвращает все залпы.
        """
        return self.salvos

    def update_rocket_coordinates(self, salvo_id: int, rocket_index: int, coordinates: Dict[str, float]):
        """
        Обновляет координаты конкретной ракеты.
        """
        salvo = self.get_salvo(salvo_id)
        if salvo and 0 <= rocket_index < len(salvo["rockets"]):
            salvo["rockets"][rocket_index]["coordinates"] = coordinates

    def update_rocket_data(self, salvo_id: int, rocket_index: int, azimuth: float, range_val: float):
        """
        Обновляет данные (азимут, дальность) конкретной ракеты.
        """
        salvo = self.get_salvo(salvo_id)
        if salvo and 0 <= rocket_index < len(salvo["rockets"]):
            salvo["rockets"][rocket_index]["azimuth"] = azimuth
            salvo["rockets"][rocket_index]["range"] = range_val
            salvo["rockets"][rocket_index]["coordinates"] = None # Сбрасываем координаты, так как они могли измениться

    def get_rockets_for_plot(self) -> Dict[int, List[Dict[str, Any]]]:
        """
        Возвращает данные о ракетах, готовые для отрисовки на графике.
        Включает рассчитанные координаты.
        """
        rockets_to_plot = {}
        for salvo in self.salvos:
            salvo_id = salvo["id"]
            rockets_to_plot[salvo_id] = []
            for rocket in salvo["rockets"]:
                if rocket["coordinates"]:
                    rockets_to_plot[salvo_id].append({
                        "x": rocket["coordinates"]["x"],
                        "y": rocket["coordinates"]["y"],
                        "azimuth": rocket["azimuth"], # Для легенды или подсказок
                        "range": rocket["range"]
                    })
        return rockets_to_plot

    def calculate_center_of_scattering(self, salvo_id: int) -> Dict[str, float] | None:
        """
        Вычисляет центр рассеивания для залпа.
        """
        salvo = self.get_salvo(salvo_id)
        if not salvo or not salvo["rockets"]:
            return None

        valid_coords = [r["coordinates"] for r in salvo["rockets"] if r["coordinates"]]
        if not valid_coords:
            return None

        sum_x = sum(c["x"] for c in valid_coords)
        sum_y = sum(c["y"] for c in valid_coords)
        count = len(valid_coords)

        return {"x": sum_x / count, "y": sum_y / count}

    def save_data(self, filename: str = "data/rockets.json"):
        """
        Сохраняет данные в JSON файл.
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.salvos, f, indent=4)
        except IOError as e:
            print(f"Ошибка сохранения данных: {e}")

    def load_data(self, filename: str = "data/rockets.json"):
        """
        Загружает данные из JSON файла.
        """
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                self.salvos = json.load(f)
                # Обновляем current_salvo_id, чтобы избежать конфликтов ID
                if self.salvos:
                    self.current_salvo_id = max(s["id"] for s in self.salvos) + 1
                else:
                    self.current_salvo_id = 0
        except FileNotFoundError:
            print(f"Файл данных '{filename}' не найден. Начинаем с пустыми данными.")
            self.salvos = []
            self.current_salvo_id = 0
        except json.JSONDecodeError:
            print(f"Ошибка декодирования JSON из файла '{filename}'. Начинаем с пустыми данными.")
            self.salvos = []
            self.current_salvo_id = 0
        except IOError as e:
            print(f"Ошибка загрузки данных: {e}")
