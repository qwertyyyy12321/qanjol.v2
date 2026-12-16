# factory.py
#
# ПАТТЕРН: Factory Method (Фабричный метод, порождающий).
# Зачем: пакеты крови бывают трёх типов, и у каждого свой срок хранения.
# Вместо того чтобы везде писать if/else "если плазма — 365 дней, если ...",
# у каждого типа есть своя фабрика. Все фабрики имеют один и тот же метод
# create_unit() (это и есть "фабричный метод"), но каждая создаёт свой пакет.
# Чтобы добавить новый тип (например, эритроциты), достаточно одного нового класса.

from models import BloodUnit


class BloodUnitFactory:
    """Базовый класс-создатель. Сам пакеты не создаёт — это делают наследники."""

    def create_unit(self, blood_type, donor_name=""):  # фабричный метод
        raise NotImplementedError


class WholeBloodFactory(BloodUnitFactory):
    def create_unit(self, blood_type, donor_name=""):
        return BloodUnit(blood_type, "Цельная кровь", 35, donor_name)


class PlasmaFactory(BloodUnitFactory):
    def create_unit(self, blood_type, donor_name=""):
        return BloodUnit(blood_type, "Плазма", 365, donor_name)


class PlateletsFactory(BloodUnitFactory):
    def create_unit(self, blood_type, donor_name=""):
        return BloodUnit(blood_type, "Тромбоциты", 5, donor_name)


# Выбор нужной фабрики по названию компонента.
FACTORIES = {
    "Цельная кровь": WholeBloodFactory(),
    "Плазма": PlasmaFactory(),
    "Тромбоциты": PlateletsFactory(),
}

COMPONENTS = list(FACTORIES.keys())


def get_factory(component):
    return FACTORIES[component]
