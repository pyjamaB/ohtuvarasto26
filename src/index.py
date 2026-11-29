"""Flask web interface for the warehouse application."""

import math

from flask import (
    Blueprint,
    Flask,
    abort,
    current_app,
    redirect,
    render_template,
    request,
    url_for,
)

from varasto import Varasto

warehouse_routes = Blueprint("warehouse", __name__)


def _render_page(error=None, status=200):
    return render_template(
        "index.html",
        warehouses=current_app.config["WAREHOUSES"],
        error=error,
    ), status


def _positive_number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number) or number <= 0:
        return None
    return number


def _apply_inventory_action(inventory, action, quantity):
    actions = {
        "add": inventory.lisaa_varastoon,
        "remove": inventory.ota_varastosta,
    }
    if action not in actions:
        abort(400)
    actions[action](quantity)


@warehouse_routes.get("/")
def index():
    return _render_page()


@warehouse_routes.post("/warehouses")
def create_warehouse():
    name = request.form.get("name", "").strip()
    volume = _positive_number(request.form.get("volume"))
    if not name or volume is None:
        return _render_page(
            "Enter a name and a positive warehouse volume.",
            400,
        )

    current_app.config["WAREHOUSES"].append({
        "name": name,
        "inventory": Varasto(volume),
    })
    return redirect(url_for("warehouse.index"))


@warehouse_routes.post("/warehouses/<int:warehouse_id>/inventory")
def update_inventory(warehouse_id):
    warehouses = current_app.config["WAREHOUSES"]
    if warehouse_id >= len(warehouses):
        abort(404)

    quantity = _positive_number(request.form.get("quantity"))
    if quantity is None:
        return _render_page("Enter a positive item quantity.", 400)

    _apply_inventory_action(
        warehouses[warehouse_id]["inventory"],
        request.form.get("action"),
        quantity,
    )

    return redirect(url_for("warehouse.index"))


def create_app():
    """Create the warehouse application."""
    flask_app = Flask(__name__)
    flask_app.config["WAREHOUSES"] = []
    flask_app.register_blueprint(warehouse_routes)
    return flask_app


app = create_app()


if __name__ == "__main__":
    app.run()
