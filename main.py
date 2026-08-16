import json
from datetime import datetime, timedelta

class Goal:
    def __init__(self, name, target_amount, category, reminder_date=None):
        self.name = name
        self.target_amount = target_amount
        self.current_balance = 0
        self.category = category
        self.status = "в процессе"
        self.reminder_date = reminder_date
        self.history = []

    def add_money(self, amount):
        if self.current_balance + amount > self.target_amount:
            self.current_balance = self.target_amount
        else:
            self.current_balance += amount
        self.history.append(("пополнение", amount, datetime.now().strftime("%Y-%m-%d %H:%M")))
        self.check_status()
        self.check_progress_notification()

    def withdraw_money(self, amount):
        if self.current_balance - amount < 0:
            print("недостаточно средств")
            return
        self.current_balance -= amount
        self.history.append(("снятие", amount, datetime.now().strftime("%Y-%m-%d %H:%M")))

    def check_status(self):
        if self.current_balance >= self.target_amount:
            self.status = "выполнена"
        else:
            self.status = "в процессе"

    def get_progress(self):
        if self.target_amount == 0:
            return 0
        return (self.current_balance / self.target_amount) * 100

    def check_progress_notification(self):
        progress = self.get_progress()
        if progress >= 50 and progress < 51:
            print(f"цель '{self.name}' достигла 50 процентов")
        elif progress >= 75 and progress < 76:
            print(f"цель '{self.name}' достигла 75 процентов")
        elif progress >= 90 and progress < 91:
            print(f"цель '{self.name}' достигла 90 процентов")

    def get_completion_date(self):
        if not self.history:
            return "нет данных для прогноза"
        total_added = sum(amount for action, amount, date in self.history if action == "пополнение")
        if total_added == 0:
            return "недостаточно данных"
        first_date_str = self.history[0][2]
        try:
            first_date = datetime.strptime(first_date_str, "%Y-%m-%d %H:%M")
            days_active = (datetime.now() - first_date).days + 1
        except:
            return "ошибка в данных"
        if days_active <= 0:
            return "недостаточно данных"
        daily_avg = total_added / days_active
        if daily_avg <= 0:
            return "недостаточно данных"
        remaining = self.target_amount - self.current_balance
        days_needed = remaining / daily_avg
        completion_date = datetime.now() + timedelta(days=days_needed)
        return completion_date.strftime("%Y-%m-%d")

    def check_reminder(self):
        if self.reminder_date:
            try:
                reminder = datetime.strptime(self.reminder_date, "%Y-%m-%d")
                if datetime.now() >= reminder and self.status == "в процессе":
                    print(f"напоминание: цель '{self.name}' должна быть выполнена к {self.reminder_date}")
            except:
                pass

    def __str__(self):
        completion_date = self.get_completion_date()
        return (f"{self.name} | {self.category} | {self.current_balance}/{self.target_amount} "
                f"| {self.status} | {self.get_progress():.1f}% | прогноз: {completion_date}")


class Kopilka:
    def __init__(self):
        self.goals = []
        self.load_data()

    def add_goal(self, name, target_amount, category, reminder_date=None):
        self.goals.append(Goal(name, target_amount, category, reminder_date))
        self.save_data()

    def delete_goal(self, name):
        self.goals = [g for g in self.goals if g.name != name]
        self.save_data()

    def get_goal(self, name):
        for goal in self.goals:
            if goal.name == name:
                return goal
        return None

    def total_progress(self):
        if not self.goals:
            return 0
        total = sum(g.get_progress() for g in self.goals)
        return total / len(self.goals)

    def list_goals(self):
        if not self.goals:
            print("нет целей")
            return
        print("\n--- все цели ---")
        for goal in self.goals:
            goal.check_reminder()
            print(goal)

    def list_by_category(self, category):
        found = [g for g in self.goals if g.category == category]
        if not found:
            print(f"нет целей в категории '{category}'")
            return
        print(f"\n--- цели в категории '{category}' ---")
        for goal in found:
            goal.check_reminder()
            print(goal)

    def save_data(self):
        data = []
        for goal in self.goals:
            data.append({
                "name": goal.name,
                "target_amount": goal.target_amount,
                "current_balance": goal.current_balance,
                "category": goal.category,
                "status": goal.status,
                "reminder_date": goal.reminder_date,
                "history": goal.history
            })
        with open("kopilka_data.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_data(self):
        try:
            with open("kopilka_data.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data:
                    goal = Goal(item["name"], item["target_amount"], item["category"], item.get("reminder_date"))
                    goal.current_balance = item["current_balance"]
                    goal.status = item["status"]
                    goal.history = item.get("history", [])
                    self.goals.append(goal)
        except FileNotFoundError:
            pass


def main():
    app = Kopilka()

    while True:
        print("\n" + "=" * 40)
        print("копилка - управление накоплениями")
        print("=" * 40)
        print("1 - добавить цель")
        print("2 - пополнить цель")
        print("3 - снять с цели")
        print("4 - показать все цели")
        print("5 - показать цели по категории")
        print("6 - удалить цель")
        print("7 - общий прогресс")
        print("8 - добавить напоминание")
        print("0 - выход")
        print("=" * 40)

        choice = input("выберите действие: ").strip()

        if choice == "0":
            print("до свидания")
            break

        elif choice == "1":
            name = input("название цели: ").strip()
            try:
                amount = float(input("итоговая сумма: "))
            except ValueError:
                print("введите число")
                continue
            category = input("категория: ").strip()
            reminder = input("дата напоминания (гггг-мм-дд, или enter для пропуска): ").strip()
            if reminder == "":
                reminder = None
            app.add_goal(name, amount, category, reminder)
            print(f"цель '{name}' добавлена")

        elif choice == "2":
            name = input("название цели: ").strip()
            goal = app.get_goal(name)
            if not goal:
                print("цель не найдена")
                continue
            try:
                amount = float(input("сумма пополнения: "))
            except ValueError:
                print("введите число")
                continue
            goal.add_money(amount)
            print(f"баланс цели '{name}' обновлён")
            app.save_data()

        elif choice == "3":
            name = input("название цели: ").strip()
            goal = app.get_goal(name)
            if not goal:
                print("цель не найдена")
                continue
            try:
                amount = float(input("сумма снятия: "))
            except ValueError:
                print("введите число")
                continue
            goal.withdraw_money(amount)
            print(f"снято с цели '{name}'")
            app.save_data()

        elif choice == "4":
            app.list_goals()

        elif choice == "5":
            category = input("введите категорию: ").strip()
            app.list_by_category(category)

        elif choice == "6":
            name = input("название цели для удаления: ").strip()
            app.delete_goal(name)
            print(f"цель '{name}' удалена")

        elif choice == "7":
            progress = app.total_progress()
            print(f"общий прогресс по всем целям: {progress:.1f}%")

        elif choice == "8":
            name = input("название цели: ").strip()
            goal = app.get_goal(name)
            if not goal:
                print("цель не найдена")
                continue
            reminder = input("дата напоминания (гггг-мм-дд): ").strip()
            goal.reminder_date = reminder
            app.save_data()
            print(f"напоминание для '{name}' установлено на {reminder}")

        else:
            print("неверный выбор")


if __name__ == "__main__":
    main()
