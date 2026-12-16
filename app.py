# app.py — запуск сайта и все маршруты (страницы).

from datetime import date

from flask import Flask, render_template, request

from models import BLOOD_TYPES
from patterns.facade import DonationFacade
from patterns.factory import COMPONENTS, get_factory
from patterns.strategies import STRATEGIES
from storage import Storage

app = Flask(__name__)
storage = Storage()  # единственное хранилище (Singleton)
donation = DonationFacade()


@app.route("/", methods=["GET", "POST"])
@app.route("/donor", methods=["GET", "POST"])
def donor_page():
    message, success = None, False
    if request.method == "POST":
        form = request.form
        last = date.fromisoformat(form["last_donation"]) if form["last_donation"] else None
        # Вся работа — одним вызовом фасада
        success, message = donation.donate(
            form["name"], int(form["age"]), float(form["weight"]), form["blood_type"], last
        )
    return render_template("donor.html", page="donor", storage=storage,
                           blood_types=BLOOD_TYPES, message=message, success=success)


@app.route("/center", methods=["GET", "POST"])
def center_page():
    message = None
    if request.method == "POST":
        action = request.form["action"]
        if action == "add":
            # новый пакет создаём через фабрику (Factory Method)
            unit = get_factory(request.form["component"]).create_unit(request.form["blood_type"])
            storage.add_unit(unit)
            message = f"Добавлен пакет №{unit.id}"
        else:
            # смена статуса — решает текущее состояние пакета (State)
            unit = storage.find_unit(int(request.form["unit_id"]))
            if action == "approve":
                message = unit.approve()
            elif action == "issue":
                message = unit.issue()
            elif action == "discard":
                message = unit.discard()
    return render_template("center.html", page="center", storage=storage,
                           blood_types=BLOOD_TYPES, components=COMPONENTS, message=message)


@app.route("/hospital", methods=["GET", "POST"])
def hospital_page():
    issued, missing = None, 0
    if request.method == "POST":
        blood_type = request.form["blood_type"]
        amount = int(request.form["amount"])
        strategy = STRATEGIES[request.form["strategy"]]  # выбранная стратегия (Strategy)

        issued = strategy.select(storage.units, blood_type, amount)
        for unit in issued:
            unit.issue()  # статус «Годен» → «Выдан» (State)

        missing = amount - len(issued)
        if missing > 0:
            storage.notifier.notify(blood_type, missing)  # оповещаем доноров (Observer)

    return render_template("hospital.html", page="hospital", storage=storage,
                           blood_types=BLOOD_TYPES, strategies=STRATEGIES,
                           issued=issued, missing=missing)


if __name__ == "__main__":
    app.run(debug=True)
