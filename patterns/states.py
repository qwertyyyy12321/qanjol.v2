# states.py
#
# ПАТТЕРН: State (Состояние, поведенческий).
# Зачем: пакет крови проходит путь  На проверке → Годен → Выдан
#                                         └──────────┴──→ Утилизирован
# Что можно делать с пакетом, зависит от его статуса (например, нельзя выдать
# непроверенный пакет). Вместо большого if/else по статусу каждый статус —
# отдельный класс, который сам знает, какие действия разрешены и в какой
# статус переходить дальше. Пакет просто передаёт действие своему состоянию.


class UnitState:
    """Базовое состояние: по умолчанию все действия запрещены."""
    name = ""
    color = "secondary"  # цвет значка на странице (Bootstrap)

    def approve(self, unit):
        return f"Нельзя признать годным: пакет «{self.name}»"

    def issue(self, unit):
        return f"Нельзя выдать: пакет «{self.name}»"

    def discard(self, unit):
        return f"Нельзя утилизировать: пакет «{self.name}»"


class TestingState(UnitState):
    name = "На проверке"
    color = "warning"

    def approve(self, unit):
        unit.state = ApprovedState()
        return f"Пакет №{unit.id} проверен и признан годным"

    def discard(self, unit):
        unit.state = DiscardedState()
        return f"Пакет №{unit.id} утилизирован"

    # issue() не переопределён → выдать непроверенный пакет нельзя


class ApprovedState(UnitState):
    name = "Годен"
    color = "success"

    def issue(self, unit):
        unit.state = IssuedState()
        return f"Пакет №{unit.id} выдан в больницу"

    def discard(self, unit):
        unit.state = DiscardedState()
        return f"Пакет №{unit.id} утилизирован"


class IssuedState(UnitState):
    name = "Выдан"
    color = "primary"
    # конечный статус — ничего делать нельзя


class DiscardedState(UnitState):
    name = "Утилизирован"
    color = "dark"
    # конечный статус — ничего делать нельзя
