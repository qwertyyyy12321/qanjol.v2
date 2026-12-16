# before_refactoring.py — КОД ДО РЕФАКТОРИНГА (для отчёта).
#
# Так выглядел бы подбор крови и смена статусов БЕЗ паттернов:
# всё в двух длинных функциях с цепочками if/else.
# Этот файл не используется сайтом — он только для сравнения.
#
# Проблемы этого кода:
#  1. Подбор: оба способа подбора смешаны в одной функции. Чтобы добавить третий
#     способ, придётся снова лезть в эту функцию и дописывать ещё один elif.
#  2. Статусы: все правила переходов в одном большом if/else. Легко ошибиться
#     (например, забыть проверку и разрешить выдать непроверенный пакет).
#     Новый статус = правка этой функции в нескольких местах.
#  3. Статус — это просто строка. Опечатка "Годн" не вызовет ошибку,
#     а тихо сломает логику.
#  4. Нарушен принцип открытости/закрытости (Open/Closed): чтобы расширить
#     поведение, приходится изменять уже работающий код.

from datetime import date


def find_blood(units, blood_type, amount, mode):
    """Подбор пакетов. units — список словарей {"id", "blood_type", "status", "expires"}."""
    result = []
    if mode == "nearest":
        # совместимость тоже прописана вручную через if/else
        for u in units:
            if u["status"] == "Годен" and u["expires"] >= date.today():
                if blood_type == "AB+":
                    result.append(u)
                elif blood_type == "AB-":
                    if u["blood_type"] in ["O-", "A-", "B-", "AB-"]:
                        result.append(u)
                elif blood_type == "A+":
                    if u["blood_type"] in ["O-", "O+", "A-", "A+"]:
                        result.append(u)
                elif blood_type == "A-":
                    if u["blood_type"] in ["O-", "A-"]:
                        result.append(u)
                elif blood_type == "B+":
                    if u["blood_type"] in ["O-", "O+", "B-", "B+"]:
                        result.append(u)
                elif blood_type == "B-":
                    if u["blood_type"] in ["O-", "B-"]:
                        result.append(u)
                elif blood_type == "O+":
                    if u["blood_type"] in ["O-", "O+"]:
                        result.append(u)
                elif blood_type == "O-":
                    if u["blood_type"] == "O-":
                        result.append(u)
        result.sort(key=lambda u: u["expires"])
    elif mode == "exact":
        for u in units:
            if u["status"] == "Годен" and u["expires"] >= date.today():
                if u["blood_type"] == blood_type:
                    result.append(u)
    else:
        print("Неизвестный способ подбора")
    return result[:amount]


def change_status(unit, action):
    """Смена статуса пакета. Возвращает сообщение."""
    if action == "approve":
        if unit["status"] == "На проверке":
            unit["status"] = "Годен"
            return "Пакет признан годным"
        elif unit["status"] == "Годен":
            return "Пакет уже годен"
        elif unit["status"] == "Выдан":
            return "Нельзя: пакет уже выдан"
        elif unit["status"] == "Утилизирован":
            return "Нельзя: пакет утилизирован"
    elif action == "issue":
        if unit["status"] == "На проверке":
            return "Нельзя выдать непроверенный пакет"
        elif unit["status"] == "Годен":
            unit["status"] = "Выдан"
            return "Пакет выдан"
        elif unit["status"] == "Выдан":
            return "Нельзя: пакет уже выдан"
        elif unit["status"] == "Утилизирован":
            return "Нельзя: пакет утилизирован"
    elif action == "discard":
        if unit["status"] == "На проверке":
            unit["status"] = "Утилизирован"
            return "Пакет утилизирован"
        elif unit["status"] == "Годен":
            unit["status"] = "Утилизирован"
            return "Пакет утилизирован"
        elif unit["status"] == "Выдан":
            return "Нельзя: пакет уже выдан"
        elif unit["status"] == "Утилизирован":
            return "Пакет уже утилизирован"
    return "Неизвестное действие"


# ---------------------------------------------------------------------------
# ПОСЛЕ РЕФАКТОРИНГА (см. папку patterns/):
#
#  find_blood()    → patterns/strategies.py (Strategy)
#      каждый способ подбора — свой класс с методом select();
#      совместимость — один словарь COMPATIBILITY в models.py вместо 8 веток if.
#
#  change_status() → patterns/states.py (State)
#      каждый статус — свой класс; он сам знает разрешённые действия.
#      Запрещённые действия по умолчанию запрещены в базовом классе.
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    units = [
        {"id": 1, "blood_type": "O-", "status": "Годен", "expires": date(2099, 1, 1)},
        {"id": 2, "blood_type": "A+", "status": "На проверке", "expires": date(2099, 1, 1)},
    ]
    print(find_blood(units, "A+", 2, "nearest"))
    print(change_status(units[1], "issue"))
    print(change_status(units[1], "approve"))
    print(change_status(units[1], "issue"))
