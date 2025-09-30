import pandas as pd
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import os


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
        except FileNotFoundError:
            # Создаем файл с базовыми категориями, если он не существует
            default_categories = pd.DataFrame({'category': ['Работа', 'Здоровье', 'Образование', 'Развлечения', 'Дом']})
            default_categories.to_csv(self.filename, index=False)
            return default_categories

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


# ------------------------------------------------------------
#  ЦЕЛИ
# ------------------------------------------------------------

class GoalManager:
    """Класс для управления целями"""

    def __init__(self, filename='goals.csv'):
        self.filename = filename
        self.goals = self.load_goals()

    def load_goals(self):
        """Загрузка целей из файла"""
        try:
            return pd.read_csv(self.filename)
        except FileNotFoundError:
            # Создаем пустой DataFrame с нужными колонками
            return pd.DataFrame(
                columns=['name', 'category', 'target_amount', 'current_balance', 'status', 'deadline', 'created_at'])

    def save_goals(self):
        """Сохранение целей в файл"""
        self.goals.to_csv(self.filename, index=False)

    def add_goal(self, name, target_amount, category, deadline=None):
        """Добавление цели"""
        if not name or not name.strip():
            raise ValueError("Название цели не может быть пустым!")

        if target_amount <= 0:
            raise ValueError("Целевая сумма должна быть положительной!")

        # Проверка существования цели без учета регистра
        existing_goals_lower = [goal.lower() for goal in
                                self.goals['name'].astype(str).tolist()] if not self.goals.empty else []
        if name.lower() in existing_goals_lower:
            raise ValueError(f"Цель '{name}' уже существует!")

        # Создаем новую цель
        new_goal = {
            'name': name,
            'category': category,
            'target_amount': target_amount,
            'current_balance': 0.0,
            'status': 'Активна',
            'deadline': deadline,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        # Добавляем цель в DataFrame
        new_goal_df = pd.DataFrame([new_goal])
        self.goals = pd.concat([self.goals, new_goal_df], ignore_index=True)
        self.save_goals()

        return f"Цель '{name}' успешно добавлена!"

    def update_balance(self, name, amount, transaction_type="пополнение"):
        """Изменение баланса цели"""
        if name not in self.goals['name'].values:
            raise ValueError(f"Цель '{name}' не найдена!")

        goal_index = self.goals[self.goals['name'] == name].index[0]
        current_balance = self.goals.at[goal_index, 'current_balance']
        target_amount = self.goals.at[goal_index, 'target_amount']

        if transaction_type == "пополнение":
            new_balance = current_balance + amount
        elif transaction_type == "снятие":
            if current_balance < amount:
                raise ValueError("Недостаточно средств на цели!")
            new_balance = current_balance - amount
        else:
            raise ValueError("Неверный тип транзакции!")

        # Проверка на превышение целевой суммы (только для пополнения)
        if transaction_type == "пополнение" and new_balance > target_amount:
            print(f"Внимание: баланс цели '{name}' превысит целевую сумму!")

        self.goals.at[goal_index, 'current_balance'] = new_balance

        # Обновление статуса
        self.update_status(name)

        self.save_goals()
        return f"Баланс цели '{name}' обновлен: {new_balance:.2f}"

    def update_status(self, name):
        """Обновление статуса цели"""
        if name not in self.goals['name'].values:
            raise ValueError(f"Цель '{name}' не найдена!")

        goal_index = self.goals[self.goals['name'] == name].index[0]
        current_balance = self.goals.at[goal_index, 'current_balance']
        target_amount = self.goals.at[goal_index, 'target_amount']

        if current_balance >= target_amount:
            self.goals.at[goal_index, 'status'] = 'Выполнена'
        else:
            self.goals.at[goal_index, 'status'] = 'Активна'

        self.save_goals()

    def get_progress(self, name):
        """Получение прогресса по цели в процентах"""
        if name not in self.goals['name'].values:
            raise ValueError(f"Цель '{name}' не найдена!")

        goal_index = self.goals[self.goals['name'] == name].index[0]
        current_balance = self.goals.at[goal_index, 'current_balance']
        target_amount = self.goals.at[goal_index, 'target_amount']

        if target_amount == 0:
            return 0

        progress = (current_balance / target_amount) * 100
        return min(progress, 100)  # Не более 100%

    def delete_goal(self, name):
        """Удаление цели"""
        if name not in self.goals['name'].values:
            raise ValueError(f"Цель '{name}' не найдена!")

        self.goals = self.goals[self.goals['name'] != name]
        self.save_goals()
        return f"Цель '{name}' успешно удалена!"

    def get_goals_by_category(self, category):
        """Получение целей по категории"""
        return self.goals[self.goals['category'] == category]

    def get_total_progress(self):
        """Подсчет общего прогресса по всем целям"""
        if self.goals.empty:
            return 0

        total_current = self.goals['current_balance'].sum()
        total_target = self.goals['target_amount'].sum()

        if total_target == 0:
            return 0

        return (total_current / total_target) * 100

    def check_progress_notification(self, name, threshold_percent):
        """Проверка достижения определенного процента накоплений"""
        progress = self.get_progress(name)
        if progress >= threshold_percent:
            return f"Поздравляем! Цель '{name}' достигла {progress:.1f}%"
        return None

    def get_goal_names(self):
        """Получить список названий всех целей"""
        return self.goals['name'].tolist() if not self.goals.empty else []


# ------------------------------------------------------------
#  ТРАНЗАКЦИИ
# ------------------------------------------------------------

class TransactionManager:
    """Класс для управления транзакциями"""

    def __init__(self, filename='transactions.csv'):
        self.filename = filename
        self.transactions = self.load_transactions()

    def load_transactions(self):
        """Загрузка транзакций из файла"""
        try:
            return pd.read_csv(self.filename)
        except FileNotFoundError:
            # Создаем пустой DataFrame с нужными колонками
            return pd.DataFrame(columns=['goal_name', 'transaction_type', 'amount', 'date'])

    def save_transactions(self):
        """Сохранение транзакций в файл"""
        self.transactions.to_csv(self.filename, index=False)

    def add_transaction(self, goal_name, transaction_type, amount, goal_manager):
        """Добавление транзакции"""
        if transaction_type not in ["пополнение", "снятие"]:
            raise ValueError("Тип транзакции должен быть 'пополнение' или 'снятие'!")

        if amount <= 0:
            raise ValueError("Сумма транзакции должна быть положительной!")

        # Проверяем достаточность средств при снятии
        if transaction_type == "снятие":
            goal_index = goal_manager.goals[goal_manager.goals['name'] == goal_name].index[0]
            current_balance = goal_manager.goals.at[goal_index, 'current_balance']
            if current_balance < amount:
                raise ValueError("Недостаточно средств на цели для снятия!")

        # Обновляем баланс цели
        goal_manager.update_balance(goal_name, amount, transaction_type)

        # Добавляем транзакцию
        new_transaction = {
            'goal_name': goal_name,
            'transaction_type': transaction_type,
            'amount': amount,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        new_transaction_df = pd.DataFrame([new_transaction])
        self.transactions = pd.concat([self.transactions, new_transaction_df], ignore_index=True)
        self.save_transactions()

        return f"Транзакция {transaction_type} на сумму {amount:.2f} для цели '{goal_name}' выполнена"

    def get_transactions_by_goal(self, goal_name):
        """Получение транзакций по цели"""
        return self.transactions[self.transactions['goal_name'] == goal_name]


# ------------------------------------------------------------
#  ОТЧЕТНОСТЬ
# ------------------------------------------------------------

class ReportManager:
    """Класс для управления отчетами"""

    def __init__(self, goal_manager, transaction_manager):
        self.goal_manager = goal_manager
        self.transaction_manager = transaction_manager

    def show_goal_progress(self, goal_name):
        """Показать прогресс по конкретной цели"""
        try:
            progress = self.goal_manager.get_progress(goal_name)
            goal_index = self.goal_manager.goals[self.goal_manager.goals['name'] == goal_name].index[0]
            current_balance = self.goal_manager.goals.at[goal_index, 'current_balance']
            target_amount = self.goal_manager.goals.at[goal_index, 'target_amount']
            status = self.goal_manager.goals.at[goal_index, 'status']

            print(f"\nЦель: {goal_name}")
            print(f"Прогресс: {progress:.1f}% ({current_balance:.2f} / {target_amount:.2f})")
            print(f"Статус: {status}")

            # Уведомление о достижении 50% и 100%
            if progress >= 100:
                print("🎉 Поздравляем! Цель достигнута!")
            elif progress >= 50:
                print("👍 Отличный прогресс! Вы на полпути к цели!")

        except ValueError as e:
            print(f"Ошибка: {e}")

    def show_thermometer_chart(self, goal_name):
        """Графическое представление прогресса в виде термометра"""
        try:
            goal_index = self.goal_manager.goals[self.goal_manager.goals['name'] == goal_name].index[0]
            current_balance = self.goal_manager.goals.at[goal_index, 'current_balance']
            target_amount = self.goal_manager.goals.at[goal_index, 'target_amount']
            progress = self.goal_manager.get_progress(goal_name)

            # Создаем график термометра
            fig, ax = plt.subplots(figsize=(10, 2))

            # Полный термометр (целевая сумма)
            ax.barh(0, target_amount, color='lightblue', alpha=0.3, height=0.6, label=f'Цель: {target_amount:.2f} руб')

            # Текущий прогресс
            ax.barh(0, current_balance, color='blue', height=0.4, label=f'Накоплено: {current_balance:.2f} руб')

            # Настройки графика
            ax.set_xlabel('Сумма (рубли)')
            ax.set_title(f'Прогресс по цели: {goal_name} ({progress:.1f}%)')
            ax.set_yticks([])
            ax.legend()

            # Добавляем вертикальные линии для лучшей читаемости
            for amount in [current_balance, target_amount]:
                ax.axvline(x=amount, color='red', linestyle='--', alpha=0.5)
                ax.text(amount, 0.2, f'{amount:.0f}', ha='center', va='bottom',
                        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))

            plt.tight_layout()
            plt.show()

        except Exception as e:
            print(f"Ошибка при построении графика: {e}")

    def show_total_progress(self):
        """Показать общий прогресс по всем целям"""
        total_progress = self.goal_manager.get_total_progress()
        total_current = self.goal_manager.goals['current_balance'].sum()
        total_target = self.goal_manager.goals['target_amount'].sum()

        print(f"\nОбщий прогресс по всем целям: {total_progress:.1f}%")
        print(f"Общая сумма накоплений: {total_current:.2f} / {total_target:.2f} руб")

        # График общего прогресса
        if not self.goal_manager.goals.empty:
            fig, ax = plt.subplots(figsize=(10, 2))
            ax.barh(0, total_target, color='lightgreen', alpha=0.3, height=0.6,
                    label=f'Общая цель: {total_target:.2f} руб')
            ax.barh(0, total_current, color='green', height=0.4,
                    label=f'Всего накоплено: {total_current:.2f} руб')

            ax.set_xlabel('Сумма (рубли)')
            ax.set_title(f'Общий прогресс по всем целям ({total_progress:.1f}%)')
            ax.set_yticks([])
            ax.legend()

            plt.tight_layout()
            plt.show()

    def show_goals_by_category(self, category):
        """Показать цели по категории"""
        category_goals = self.goal_manager.get_goals_by_category(category)
        if category_goals.empty:
            print(f"\nВ категории '{category}' нет целей")
            return

        print(f"\nЦели в категории '{category}':")
        for _, goal in category_goals.iterrows():
            progress = (goal['current_balance'] / goal['target_amount']) * 100
            print(
                f"  - {goal['name']}: {progress:.1f}% ({goal['current_balance']:.2f} / {goal['target_amount']:.2f} руб)")

    def show_all_goals(self):
        """Показать все цели"""
        if self.goal_manager.goals.empty:
            print("\nНет сохраненных целей")
            return

        print("\nВсе цели:")
        for _, goal in self.goal_manager.goals.iterrows():
            progress = (goal['current_balance'] / goal['target_amount']) * 100
            deadline_info = f", срок: {goal['deadline']}" if pd.notna(goal['deadline']) else ""
            print(f"  - {goal['name']} [{goal['category']}]: {progress:.1f}% " +
                  f"({goal['current_balance']:.2f} / {goal['target_amount']:.2f} руб)" +
                  f" - {goal['status']}{deadline_info}")

    def plot_goals_progress(self):
        """Построение графика прогресса по целям"""
        if self.goal_manager.goals.empty:
            print("Нет целей для построения графика")
            return

        goals = self.goal_manager.goals
        goal_names = goals['name'].tolist()
        progress_percentages = [self.goal_manager.get_progress(name) for name in goal_names]

        plt.figure(figsize=(10, 6))
        bars = plt.bar(goal_names, progress_percentages, color='skyblue')
        plt.xlabel('Цели')
        plt.ylabel('Прогресс (%)')
        plt.title('Прогресс по целям накопления')
        plt.xticks(rotation=45, ha='right')
        plt.ylim(0, 100)

        # Добавляем значения на столбцы
        for bar, percentage in zip(bars, progress_percentages):
            plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                     f'{percentage:.1f}%', ha='center', va='bottom')

        plt.tight_layout()
        plt.show()

    def check_deadlines(self):
        """Проверка сроков целей и напоминания"""
        today = datetime.now()
        upcoming_deadlines = []

        for _, goal in self.goal_manager.goals.iterrows():
            if goal['deadline'] and pd.notna(goal['deadline']):
                try:
                    deadline = pd.to_datetime(goal['deadline'])
                    days_until_deadline = (deadline - today).days

                    if 0 <= days_until_deadline <= 7:
                        progress = self.goal_manager.get_progress(goal['name'])
                        upcoming_deadlines.append({
                            'name': goal['name'],
                            'deadline': deadline.strftime('%Y-%m-%d'),
                            'days_left': days_until_deadline,
                            'progress': progress
                        })
                except:
                    continue

        if upcoming_deadlines:
            print("\nБлижайшие сроки целей:")
            for deadline in upcoming_deadlines:
                print(f"  - {deadline['name']}: {deadline['deadline']} " +
                      f"(осталось {deadline['days_left']} дней, прогресс: {deadline['progress']:.1f}%)")
        else:
            print("\nНет ближайших сроков")

        return upcoming_deadlines

    def estimate_completion_date(self, goal_name):
        """Оценка даты завершения цели на основе прогресса"""
        try:
            goal_index = self.goal_manager.goals[self.goal_manager.goals['name'] == goal_name].index[0]
            goal = self.goal_manager.goals.iloc[goal_index]

            current_balance = goal['current_balance']
            target_amount = goal['target_amount']
            remaining_amount = target_amount - current_balance

            if remaining_amount <= 0:
                return "Цель уже достигнута!"

            # Анализируем историю пополнений
            goal_transactions = self.transaction_manager.get_transactions_by_goal(goal_name)
            deposits = goal_transactions[goal_transactions['transaction_type'] == 'пополнение']

            if len(deposits) < 2:
                return "Недостаточно данных для оценки даты завершения"

            # Вычисляем среднюю частоту и сумму пополнений
            deposits['date'] = pd.to_datetime(deposits['date'])
            deposits = deposits.sort_values('date')

            time_intervals = []
            for i in range(1, len(deposits)):
                time_diff = (deposits.iloc[i]['date'] - deposits.iloc[i - 1]['date']).days
                if time_diff > 0:
                    time_intervals.append(time_diff)

            if not time_intervals:
                return "Недостаточно данных для оценки даты завершения"

            avg_interval = sum(time_intervals) / len(time_intervals)
            avg_deposit = deposits['amount'].mean()

            # Оцениваем дату завершения
            estimated_deposits_needed = remaining_amount / avg_deposit
            estimated_days_needed = estimated_deposits_needed * avg_interval

            completion_date = datetime.now() + timedelta(days=estimated_days_needed)

            return f"Предполагаемая дата завершения: {completion_date.strftime('%Y-%m-%d')}"

        except Exception as e:
            return f"Ошибка при оценке даты завершения: {e}"


# ------------------------------------------------------------
#  МЕНЮ УПРАВЛЕНИЯ
# ------------------------------------------------------------

class MenuManager:
    """Класс для управления меню приложения"""

    def __init__(self):
        self.category_manager = CategoryManager()
        self.goal_manager = GoalManager()
        self.transaction_manager = TransactionManager()
        self.report_manager = ReportManager(self.goal_manager, self.transaction_manager)

    def display_main_menu(self):
        """Отображение главного меню"""
        print("\n" + "=" * 50)
        print("          КОПИЛКА - Управление накоплениями")
        print("=" * 50)
        print("1. Добавить цель")
        print("2. Просмотреть все цели")
        print("3. Просмотреть прогресс по цели")
        print("4. Пополнить цель")
        print("5. Снять средства с цели")
        print("6. Удалить цель")
        print("7. Добавить категорию")
        print("8. Просмотреть категории")
        print("9. Просмотреть цели по категории")
        print("10. Общий прогресс по всем целям")
        print("11. Проверить ближайшие сроки")
        print("12. Оценить дату завершения цели")
        print("13. Показать график прогресса")
        print("0. Выход")
        print("=" * 50)

    def add_goal_menu(self):
        """Меню добавления цели"""
        print("\n--- Добавление новой цели ---")

        name = input("Введите название цели: ").strip()
        if not name:
            print("Ошибка: название цели не может быть пустым!")
            return

        try:
            target_amount = float(input("Введите целевую сумму: "))
            if target_amount <= 0:
                print("Ошибка: целевая сумма должна быть положительной!")
                return
        except ValueError:
            print("Ошибка: введите корректную сумму!")
            return

        # Показать доступные категории
        categories = self.category_manager.get_categories()
        print("\nДоступные категории:")
        for i, category in enumerate(categories, 1):
            print(f"{i}. {category}")
        print("0. Ввести новую категорию")

        try:
            category_choice = int(input("Выберите категорию: "))
            if category_choice == 0:
                new_category = input("Введите новую категорию: ").strip()
                if new_category:
                    try:
                        self.category_manager.add_category(new_category)
                        category = new_category
                    except ValueError as e:
                        print(f"Ошибка: {e}")
                        return
                else:
                    print("Ошибка: название категории не может быть пустым!")
                    return
            elif 1 <= category_choice <= len(categories):
                category = categories[category_choice - 1]
            else:
                print("Ошибка: неверный выбор категории!")
                return
        except ValueError:
            print("Ошибка: введите число!")
            return

        deadline = input("Введите срок выполнения (гггг-мм-дд) или нажмите Enter чтобы пропустить: ").strip()
        if not deadline:
            deadline = None

        try:
            result = self.goal_manager.add_goal(name, target_amount, category, deadline)
            print(f"✅ {result}")
        except ValueError as e:
            print(f"❌ Ошибка: {e}")

    def view_goals_menu(self):
        """Меню просмотра целей"""
        self.report_manager.show_all_goals()

    def view_progress_menu(self):
        """Меню просмотра прогресса по цели"""
        goals = self.goal_manager.get_goal_names()
        if not goals:
            print("Нет сохраненных целей")
            return

        print("\nДоступные цели:")
        for i, goal in enumerate(goals, 1):
            print(f"{i}. {goal}")

        try:
            choice = int(input("Выберите цель: "))
            if 1 <= choice <= len(goals):
                goal_name = goals[choice - 1]
                self.report_manager.show_goal_progress(goal_name)
                self.report_manager.show_thermometer_chart(goal_name)
            else:
                print("Ошибка: неверный выбор!")
        except ValueError:
            print("Ошибка: введите число!")

    def add_funds_menu(self):
        """Меню пополнения цели"""
        goals = self.goal_manager.get_goal_names()
        if not goals:
            print("Нет сохраненных целей")
            return

        print("\nДоступные цели:")
        for i, goal in enumerate(goals, 1):
            print(f"{i}. {goal}")

        try:
            choice = int(input("Выберите цель: "))
            if 1 <= choice <= len(goals):
                goal_name = goals[choice - 1]
                amount = float(input("Введите сумму для пополнения: "))

                if amount <= 0:
                    print("Ошибка: сумма должна быть положительной!")
                    return

                try:
                    result = self.transaction_manager.add_transaction(goal_name, "пополнение", amount,
                                                                      self.goal_manager)
                    print(f"✅ {result}")
                except ValueError as e:
                    print(f"❌ Ошибка: {e}")
            else:
                print("Ошибка: неверный выбор!")
        except ValueError:
            print("Ошибка: введите корректное число!")

    def withdraw_funds_menu(self):
        """Меню снятия средств с цели"""
        goals = self.goal_manager.get_goal_names()
        if not goals:
            print("Нет сохраненных целей")
            return

        print("\nДоступные цели:")
        for i, goal in enumerate(goals, 1):
            print(f"{i}. {goal}")

        try:
            choice = int(input("Выберите цель: "))
            if 1 <= choice <= len(goals):
                goal_name = goals[choice - 1]
                amount = float(input("Введите сумму для снятия: "))

                if amount <= 0:
                    print("Ошибка: сумма должна быть положительной!")
                    return

                try:
                    result = self.transaction_manager.add_transaction(goal_name, "снятие", amount, self.goal_manager)
                    print(f"✅ {result}")
                except ValueError as e:
                    print(f"❌ Ошибка: {e}")
            else:
                print("Ошибка: неверный выбор!")
        except ValueError:
            print("Ошибка: введите корректное число!")

    def delete_goal_menu(self):
        """Меню удаления цели"""
        goals = self.goal_manager.get_goal_names()
        if not goals:
            print("Нет сохраненных целей")
            return

        print("\nДоступные цели:")
        for i, goal in enumerate(goals, 1):
            print(f"{i}. {goal}")

        try:
            choice = int(input("Выберите цель для удаления: "))
            if 1 <= choice <= len(goals):
                goal_name = goals[choice - 1]
                confirm = input(f"Вы уверены, что хотите удалить цель '{goal_name}'? (y/n): ").lower()
                if confirm == 'y':
                    result = self.goal_manager.delete_goal(goal_name)
                    print(f"✅ {result}")
                else:
                    print("Удаление отменено")
            else:
                print("Ошибка: неверный выбор!")
        except ValueError:
            print("Ошибка: введите число!")

    def add_category_menu(self):
        """Меню добавления категории"""
        new_category = input("Введите название новой категории: ").strip()
        if not new_category:
            print("Ошибка: название категории не может быть пустым!")
            return

        try:
            result = self.category_manager.add_category(new_category)
            print(f"✅ {result}")
        except ValueError as e:
            print(f"❌ Ошибка: {e}")

    def view_categories_menu(self):
        """Меню просмотра категорий"""
        categories = self.category_manager.get_categories()
        print("\nДоступные категории:")
        for i, category in enumerate(categories, 1):
            print(f"{i}. {category}")

    def view_goals_by_category_menu(self):
        """Меню просмотра целей по категории"""
        categories = self.category_manager.get_categories()
        if not categories:
            print("Нет сохраненных категорий")
            return

        print("\nДоступные категории:")
        for i, category in enumerate(categories, 1):
            print(f"{i}. {category}")

        try:
            choice = int(input("Выберите категорию: "))
            if 1 <= choice <= len(categories):
                category = categories[choice - 1]
                self.report_manager.show_goals_by_category(category)
            else:
                print("Ошибка: неверный выбор!")
        except ValueError:
            print("Ошибка: введите число!")

    def run(self):
        """Запуск главного меню"""
        while True:
            self.display_main_menu()
            choice = input("Выберите действие: ").strip()

            if choice == '0':
                print("Выход из приложения. До свидания!")
                break
            elif choice == '1':
                self.add_goal_menu()
            elif choice == '2':
                self.view_goals_menu()
            elif choice == '3':
                self.view_progress_menu()
            elif choice == '4':
                self.add_funds_menu()
            elif choice == '5':
                self.withdraw_funds_menu()
            elif choice == '6':
                self.delete_goal_menu()
            elif choice == '7':
                self.add_category_menu()
            elif choice == '8':
                self.view_categories_menu()
            elif choice == '9':
                self.view_goals_by_category_menu()
            elif choice == '10':
                self.report_manager.show_total_progress()
            elif choice == '11':
                self.report_manager.check_deadlines()
            elif choice == '12':
                self.estimate_completion_menu()
            elif choice == '13':
                self.report_manager.plot_goals_progress()
            else:
                print("❌ Неверный выбор! Попробуйте снова.")

            input("\nНажмите Enter чтобы продолжить...")

    def estimate_completion_menu(self):
        """Меню оценки даты завершения"""
        goals = self.goal_manager.get_goal_names()
        if not goals:
            print("Нет сохраненных целей")
            return

        print("\nДоступные цели:")
        for i, goal in enumerate(goals, 1):
            print(f"{i}. {goal}")

        try:
            choice = int(input("Выберите цель: "))
            if 1 <= choice <= len(goals):
                goal_name = goals[choice - 1]
                result = self.report_manager.estimate_completion_date(goal_name)
                print(f"\n{result}")
            else:
                print("Ошибка: неверный выбор!")
        except ValueError:
            print("Ошибка: введите число!")


# ------------------------------------------------------------
#  ЗАПУСК ПРИЛОЖЕНИЯ
# ------------------------------------------------------------

if __name__ == "__main__":
    app = MenuManager()
    app.run()