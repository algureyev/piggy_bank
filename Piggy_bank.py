import pandas as pd
from datetime import datetime, timedelta

# ------------------------------------------------------------
#  ЦЕЛИ
# ------------------------------------------------------------

class Goal:
    """Отдельный класс для управления целями"""
    def __init__(self, name, target_amount, category, deadline=None):
        self.name = name # Название цели
        self.target_amount = target_amount
        self.current_balance = 0.0 # Текущий баланс
        self.category = category # Категория
        self.status = "Активна"
        self.deadline = deadline
        self.created_at = datetime.now()
        self.history = []

#остановился
    def get_goal(self, name_goal):
        """Получить список целей"""
        try:
            return pd.read_csv('goals.csv')
        except FileNotFoundError as e:
            print(f"Ошибка загрузки файла: {e}.\nФайл 'goals.csv' не найден")


    def append_goal(self):
        """Добавление цели"""
        try:


# ------------------------------------------------------------
#  КАТЕГОРИИ
# ------------------------------------------------------------

class CategoryManager:
    """Отдельный класс для управления категориями"""

    def __init__(self, filename='category.csv'):
        self.filename = filename
        self.categories = self.load_categories()

    def load_categories(self):
        """Загрузка категорий из файла"""
        try:
            return pd.read_csv(self.filename)
        except FileNotFoundError as e:
            print(f"Ошибка загрузки файла: {e}.\nФайл '{self.filename}' не найден")

    def get_categories(self):
        """Получить список всех категорий"""
        return self.categories['category'].tolist()

    def add_category(self, new_category):
        """Добавление категорий"""
        if not new_category or not new_category.strip():
            raise ValueError("Название категории не может быть пустым!")

        new_category = new_category.strip()

        # Проверка существования категории без учета регистра
        existing_categories_lower = [cat.lower() for cat in self.get_categories()]
        if new_category.lower() in existing_categories_lower:
            # Найдем оригинальное название для сообщения об ошибке
            original_name = next((cat for cat in self.get_categories()
                                  if cat.lower() == new_category.lower()), new_category)
            raise ValueError(f"Категория '{original_name}' уже существует!")

            # Добавить новую категорию
            new_category_df = pd.DataFrame({'category': [new_category]})
            self.categories = pd.concat([self.categories, new_category_df], ignore_index=True)
            self.categories.to_csv(self.filename, index=False)

            return f"Категория '{new_category}' успешно добавлена!"


