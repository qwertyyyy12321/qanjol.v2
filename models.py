# models.py — простые классы данных: Donor (донор) и BloodUnit (пакет крови),
# а также таблица совместимости групп крови.

from datetime import date, timedelta

from patterns.states import TestingState


# Совместимость групп крови.
# Ключ — группа ПОЛУЧАТЕЛЯ (пациента), значение — группы ДОНОРОВ, которые ему подходят.
# O- подходит всем (есть в каждом списке), AB+ может получать от всех.
COMPATIBILITY = {
    "O-":  ["O-"],
    "O+":  ["O-", "O+"],
    "A-":  ["O-", "A-"],
    "A+":  ["O-", "O+", "A-", "A+"],
    "B-":  ["O-", "B-"],
    "B+":  ["O-", "O+", "B-", "B+"],
    "AB-": ["O-", "A-", "B-", "AB-"],
    "AB+": ["O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"],
}

BLOOD_TYPES = list(COMPATIBILITY.keys())


def is_compatible(donor_type, recipient_type):
    """Можно ли перелить кровь группы donor_type пациенту с группой recipient_type."""
    return donor_type in COMPATIBILITY[recipient_type]


class Donor:
    def __init__(self, name, age, weight, blood_type, last_donation=None):
        self.name = name
        self.age = age
        self.weight = weight
        self.blood_type = blood_type
        self.last_donation = last_donation  # дата последней сдачи или None

    def check_eligibility(self):
        """Проверяет правила. Возвращает (можно_ли, причина)."""
        if self.age < 18 or self.age > 65:
            return False, "Возраст должен быть от 18 до 65 лет"
        if self.weight < 50:
            return False, "Вес должен быть не меньше 50 кг"
        if self.last_donation is not None:
            days = (date.today() - self.last_donation).days
            if days < 60:
                return False, f"С последней сдачи прошло {days} дн., нужно минимум 60"
        return True, "Можно сдавать кровь"


class BloodUnit:
    def __init__(self, blood_type, component, shelf_life_days, donor_name=""):
        self.id = None  # номер присвоит хранилище при сохранении
        self.blood_type = blood_type
        self.component = component  # "Цельная кровь", "Плазма", "Тромбоциты"
        self.donor_name = donor_name
        self.created = date.today()
        self.expires = self.created + timedelta(days=shelf_life_days)
        self.state = TestingState()  # новый пакет всегда сначала на проверке

    def days_left(self):
        """Сколько дней осталось до конца срока годности."""
        return (self.expires - date.today()).days

    @property
    def status(self):
        return self.state.name

    # Пакет сам ничего не решает — передаёт действие текущему состоянию (State)
    def approve(self):
        return self.state.approve(self)

    def issue(self):
        return self.state.issue(self)

    def discard(self):
        return self.state.discard(self)
