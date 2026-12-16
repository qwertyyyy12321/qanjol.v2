# facade.py
#
# ПАТТЕРН: Facade (Фасад, структурный).
# Зачем: сдача крови — это несколько шагов в разных частях программы:
#   1) создать донора и проверить правила (models.py),
#   2) создать пакет крови (factory.py),
#   3) сохранить донора и пакет (storage.py).
# Фасад прячет все эти шаги за ОДНИМ простым методом donate().
# Страница донора в app.py вызывает только его и не знает о деталях.

from datetime import date

from models import Donor
from patterns.factory import get_factory
from storage import Storage


class DonationFacade:
    def __init__(self):
        self.storage = Storage()

    def donate(self, name, age, weight, blood_type, last_donation=None):
        """Возвращает (успех, сообщение)."""
        # 1. Проверка донора
        donor = Donor(name, age, weight, blood_type, last_donation)
        ok, reason = donor.check_eligibility()
        if not ok:
            return False, reason

        # 2. Создание пакета (донор сдаёт цельную кровь)
        unit = get_factory("Цельная кровь").create_unit(blood_type, name)

        # 3. Сохранение
        donor.last_donation = date.today()
        self.storage.add_donor(donor)
        self.storage.add_unit(unit)
        return True, f"{name}, спасибо! Вы записаны, создан пакет №{unit.id} ({blood_type})."
