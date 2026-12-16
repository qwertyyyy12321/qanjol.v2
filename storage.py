# storage.py — хранилище данных сайта.
#
# ПАТТЕРН: Singleton (Одиночка, порождающий).
# Зачем: всем частям сайта (донор, центр крови, больница) нужен ОДИН и тот же
# список доноров и пакетов. Singleton гарантирует, что объект Storage создаётся
# только один раз, а каждый следующий вызов Storage() возвращает тот же объект.

from datetime import date, timedelta

from models import Donor
from patterns.factory import get_factory
from patterns.observer import DonorObserver, ShortageNotifier


class Storage:
    _instance = None  # здесь хранится единственный экземпляр

    def __new__(cls):
        # __new__ вызывается ДО __init__ и решает, какой объект вернуть.
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.donors = []
            cls._instance.units = []
            cls._instance.next_unit_id = 1
            cls._instance.notifier = ShortageNotifier()  # рассылка уведомлений (Observer)
            cls._instance._load_demo_data()
        return cls._instance

    def add_donor(self, donor):
        self.donors.append(donor)
        # каждый записанный донор подписывается на уведомления о нехватке крови
        self.notifier.subscribe(DonorObserver(donor))

    def add_unit(self, unit):
        unit.id = self.next_unit_id
        self.next_unit_id += 1
        self.units.append(unit)

    def find_unit(self, unit_id):
        for unit in self.units:
            if unit.id == unit_id:
                return unit
        return None

    def _load_demo_data(self):
        """Демо-данные, чтобы при запуске сайт не был пустым."""
        today = date.today()
        self.add_donor(Donor("Айгерим", 25, 58, "O-", today - timedelta(days=90)))
        self.add_donor(Donor("Ерлан", 34, 80, "A+", today - timedelta(days=20)))
        self.add_donor(Donor("Дана", 41, 65, "B+", None))
        self.add_donor(Donor("Нурлан", 29, 72, "O+", today - timedelta(days=120)))

        # Пакеты создаём через фабрики (Factory Method)
        self.add_unit(get_factory("Цельная кровь").create_unit("O-", "Айгерим"))
        self.add_unit(get_factory("Плазма").create_unit("A+", "Ерлан"))
        self.add_unit(get_factory("Тромбоциты").create_unit("O+", "Нурлан"))

        # Первые два пакета уже проверены, третий пока на проверке
        self.units[0].approve()
        self.units[1].approve()
