import copy
from flask import Flask, jsonify, render_template, request
from menu import Menu, resources as INITIAL_RESOURCES

app = Flask(__name__)

state = {
    "resources": copy.deepcopy(INITIAL_RESOURCES),
    "machine_on": True,
    "orders": [],
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/state", methods=["GET"])
def get_state():
    return jsonify(
        {
            "menu": Menu,
            "resources": state["resources"],
            "machine_on": state["machine_on"],
            "orders": state["orders"],
        }
    )


@app.route("/api/vend", methods=["POST"])
def vend_coffee():
    if not state["machine_on"]:
        return jsonify({"ok": False, "message": "Machine is powered OFF."}), 400

    data = request.get_json(silent=True) or {}
    drink_name = str(data.get("drink", "")).strip().lower()
    sugar = str(data.get("sugar", "No Sugar")).strip()

    try:
        money_given = float(data.get("money", 0))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "message": "Please enter a valid dollar amount."}), 400

    if drink_name not in Menu:
        return jsonify({"ok": False, "message": "We don't have that drink."}), 404

    drink = Menu[drink_name]
    cost = drink["cost"]

    missing = [
        item for item, amount in drink["ingredients"].items()
        if state["resources"].get(item, 0) < amount
    ]
    if missing:
        return (
            jsonify(
                {
                    "ok": False,
                    "message": f"Out of {', '.join(missing)}. Please refill the machine!",
                    "resources": state["resources"],
                }
            ),
            400,
        )

    if money_given < cost:
        short_by = cost - money_given
        return (
            jsonify(
                {
                    "ok": False,
                    "message": f"Need ${short_by:.2f} more for {drink_name.title()}.",
                }
            ),
            400,
        )

    for item, amount in drink["ingredients"].items():
        state["resources"][item] -= amount
    state["resources"]["money"] = round(state["resources"]["money"] + cost, 2)

    change = round(money_given - cost, 2)
    state["orders"].insert(
        0,
        {
            "drink": drink_name.title(),
            "sugar": sugar,
            "cost": cost,
            "change": change,
        },
    )

    return jsonify(
        {
            "ok": True,
            "drink": drink_name,
            "sugar": sugar,
            "change": change,
            "message": f"Here is your {drink_name} ({sugar})! ☕ Have a great day :)",
            "resources": state["resources"],
            "orders": state["orders"],
        }
    )


@app.route("/api/refill", methods=["POST"])
def refill():
    for key in ("water", "milk", "coffee"):
        state["resources"][key] = INITIAL_RESOURCES[key]
    return jsonify(
        {
            "ok": True,
            "message": "Water, milk, and coffee tanks refilled to 100%!",
            "resources": state["resources"],
        }
    )


@app.route("/api/power", methods=["POST"])
def toggle_power():
    state["machine_on"] = not state["machine_on"]
    msg = (
        "Machine online! Pick a drink code."
        if state["machine_on"]
        else "Shutting down the machine..."
    )
    return jsonify(
        {
            "ok": True,
            "machine_on": state["machine_on"],
            "message": msg,
        }
    )


@app.route("/api/reset", methods=["POST"])
def reset_machine():
    state["resources"] = copy.deepcopy(INITIAL_RESOURCES)
    state["machine_on"] = True
    state["orders"] = []
    return jsonify(
        {
            "ok": True,
            "message": "Machine reset to factory defaults.",
            "resources": state["resources"],
            "machine_on": state["machine_on"],
            "orders": state["orders"],
        }
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
