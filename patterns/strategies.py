# strategies.py
#
# ПАТТЕРН: Strategy (Стратегия, поведенческий).
# Зачем: подбирать пакеты для больницы можно по-разному. Каждый способ подбора —
# отдельный класс с одинаковым методом select(). Страница больницы просто берёт
# выбранную стратегию и вызывает select(), не зная, как именно она работает.
# Новый способ подбора = новый класс, старый код менять не нужно.

from models import is_compatible


class MatchStrategy:
    name = ""

    def select(self, units, blood_type, amount):
        """Возвращает список подходящих пакетов (не больше amount)."""
        raise NotImplementedError


class NearestExpiryStrategy(MatchStrategy):
    name = "Сначала с ближайшим сроком годности (любая совместимая группа)"

    def select(self, units, blood_type, amount):
        suitable = [u for u in units
                    if u.status == "Годен" and u.days_left() >= 0
                    and is_compatible(u.blood_type, blood_type)]
        suitable.sort(key=lambda u: u.expires)  # сначала те, что скоро испортятся
        return suitable[:amount]


class ExactMatchStrategy(MatchStrategy):
    name = "Только точное совпадение группы"

    def select(self, units, blood_type, amount):
        suitable = [u for u in units
                    if u.status == "Годен" and u.days_left() >= 0
                    and u.blood_type == blood_type]
        return suitable[:amount]


STRATEGIES = {
    "nearest": NearestExpiryStrategy(),
    "exact": ExactMatchStrategy(),
}
