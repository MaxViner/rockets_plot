import math

def calculate_rocket_coordinates(
    launch_course: float,
    meteo_data: dict,
    launch_params: dict,
    azimuth: float,
    range_val: float
) -> Dict[str, float]:
    """
    Упрощенный расчет координат падения ракеты.
    В реальном приложении здесь будет более сложная модель траектории.

    Args:
        launch_course (float): Курс пуска (в градусах).
        meteo_data (dict): Метеоданные {'wind_speed': float, 'wind_direction': float}.
        launch_params (dict): Параметры пуска {'speed': float, 'height': float}.
        azimuth (float): Азимут ракеты (в градусах).
        range_val (float): Дальность ракеты (в метрах).

    Returns:
        Dict[str, float]: Словарь с координатами {'x': float, 'y': float}.
    """
    # Примерная модель:
    # Координаты зависят от курса пуска, азимута и дальности.
    # Метеоданные и параметры пуска влияют на точность и рассеивание.

    # Преобразуем градусы в радианы для тригонометрических функций
    launch_course_rad = math.radians(launch_course)
    azimuth_rad = math.radians(azimuth)

    # Базовые координаты без учета внешних факторов (простое преобразование полярных координат)
    # Предполагаем, что дальность - это расстояние от точки старта, а азимут - угол относительно оси X
    # Или, что более вероятно, азимут - это угол от направления пуска.
    # Для простоты, будем считать, что азимут - это угол от курcа пуска.
    # И дальность - это расстояние.

    # Если азимут - это угол относительно курса пуска:
    # x = range_val * cos(azimuth_rad)
    # y = range_val * sin(azimuth_rad)

    # Если азимут - это абсолютный угол (например, от севера):
    # Для этого нам нужно знать, как launch_course связан с абсолютным направлением.
    # Давайте предположим, что launch_course - это направление, откуда мы смотрим на ракету.
    # И азимут - это угол в плоскости XY относительно этого направления.

    # Более реалистичный подход:
    # Пусть launch_course - это направление "вперед" по оси X.
    # Азимут - это угол в горизонтальной плоскости.
    # Дальность - это расстояние.

    # Если курс пуска 0 градусов (например, вдоль оси X), а азимут 0 градусов (тоже вдоль оси X)
    # то ракета летит прямо.

    # Для упрощения:
    # Предположим, что launch_course определяет направление "основной" оси.
    # Азимут - это отклонение от этой оси в горизонтальной плоскости.
    # Дальность - это расстояние, которое ракета пролетает.

    # Пример:
    # launch_course = 90 (вдоль оси Y)
    # azimuth = 30 (отклонение от оси Y)
    # range_val = 1000

    # Преобразуем launch_course в вектор направления
    launch_dir_x = math.cos(launch_course_rad)
    launch_dir_y = math.sin(launch_course_rad)

    # Преобразуем азимут в вектор отклонения (перпендикулярный launch_dir)
    # Если launch_course = 0 (вдоль X), то перпендикуляр - вдоль Y.
    # Если launch_course = 90 (вдоль Y), то перпендикуляр - вдоль X (отрицательный).
    perp_dir_x = -launch_dir_y
    perp_dir_y = launch_dir_x

    # Рассчитываем координаты, учитывая азимут
    # x = range_val * (launch_dir_x * cos(azimuth_rad) + perp_dir_x * sin(azimuth_rad))
    # y = range_val * (launch_dir_y * cos(azimuth_rad) + perp_dir_y * sin(azimuth_rad))

    # Альтернативный, более простой вариант:
    # Пусть launch_course - это базовое направление (например, 0 = восток, 90 = север).
    # Азимут - это угол отклонения от этого направления.
    # Дальность - расстояние.

    # Давайте сделаем так:
    # launch_course - это угол в градусах (0 - восток, 90 - север, 180 - запад, 270 - юг).
    # Азимут - это угол в горизонтальной плоскости относительно направления пуска.
    # Дальность - это расстояние.

    # Координаты X и Y относительно точки старта.
    # Предположим, что точка старта находится в (0, 0).

    # Угол в абсолютной системе координат, куда летит ракета
    absolute_angle_rad = math.radians(launch_course) + math.radians(azimuth)

    # Рассчитываем X и Y координаты, добавляя небольшое случайное отклонение для симуляции рассеивания
    # Здесь можно добавить влияние meteo_data и launch_params
    # Например, ветер может смещать ракету, а скорость и высота влияют на максимальную дальность и точность.

    # Упрощенное влияние ветра:
    wind_speed = meteo_data.get('wind_speed', 0)
    wind_direction = math.radians(meteo_data.get('wind_direction', 0))

    # Направление ветра в виде вектора
    wind_vector_x = wind_speed * math.cos(wind_direction)
    wind_vector_y = wind_speed * math.sin(wind_direction)

    # Базовые координаты без учета ветра
    base_x = range_val * math.cos(absolute_angle_rad)
    base_y = range_val * math.sin(absolute_angle_rad)

    # Применяем ветер (очень упрощенно, как смещение)
    # В реальной модели ветер будет влиять на траекторию по всей длине полета.
    scatter_factor = 0.05 # Коэффициент рассеивания, можно сделать зависимым от launch_params
    random_x_offset = (random.random() - 0.5) * range_val * scatter_factor * (1 + wind_speed/10) # Добавляем случайное отклонение
    random_y_offset = (random.random() - 0.5) * range_val * scatter_factor * (1 + wind_speed/10)

    # Конечные координаты
    final_x = base_x + random_x_offset + wind_vector_x * (range_val / 1000) # Примерное влияние ветра
    final_y = base_y + random_y_offset + wind_vector_y * (range_val / 1000)

    return {"x": final_x, "y": final_y}

# Импортируем random для случайного рассеивания
import random