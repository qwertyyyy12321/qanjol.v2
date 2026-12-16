# observer.py
#
# ПАТТЕРН: Observer (Наблюдатель, поведенческий).
# Зачем: когда больнице не хватает крови, нужно оповестить доноров.
# ShortageNotifier ("издатель") хранит список подписчиков и при нехватке
# вызывает у каждого update(). DonorObserver ("подписчик") сам решает,
# касается ли его это сообщение (подходит ли его группа крови).
# Издатель не знает подробностей о донорах — он просто рассылает событие.

from models import is_compatible


class DonorObserver:
    """Подписчик: один донор и его «почтовый ящик» с уведомлениями."""

    def __init__(self, donor):
        self.donor = donor
        self.inbox = []

    def update(self, blood_type, missing):
        if is_compatible(self.donor.blood_type, blood_type):
            self.inbox.append(
                f"Больнице не хватает {missing} пак. крови {blood_type}. "
                f"Ваша группа {self.donor.blood_type} подходит — приходите сдать кровь!"
            )


class ShortageNotifier:
    """Издатель: хранит подписчиков и оповещает их о нехватке крови."""

    def __init__(self):
        self.observers = []

    def subscribe(self, observer):
        self.observers.append(observer)

    def notify(self, blood_type, missing):
        for observer in self.observers:
            observer.update(blood_type, missing)
