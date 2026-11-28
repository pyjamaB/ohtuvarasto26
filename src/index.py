"""Flask web interface for the warehouse application."""

import math

from flask import Flask, abort, redirect, render_template, request, url_for

from varasto import Varasto


def create_app():
    """Create the warehouse application."""
    app = Flask(__name__)
    app.config["WAREHOUSES"] = []

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            warehouses=app.config["WAREHOUSES"],
        )

    @app.post("/warehouses")
    def create_warehouse():
        name = request.form.get("name", "").strip()
        try:
            volume = float(request.form.get("volume", ""))
        except ValueError:
            return render_template(
                "index.html",
                warehouses=app.config["WAREHOUSES"],
                error="Enter a valid warehouse volume.",
            ), 400

        if not name or not math.isfinite(volume) or volume <= 0:
            return render_template(
                "index.html",
                warehouses=app.config["WAREHOUSES"],
                error="Enter a name and a positive warehouse volume.",
            ), 400

        app.config["WAREHOUSES"].append({
            "name": name,
            "inventory": Varasto(volume),
        })
        return redirect(url_for("index"))

    @app.post("/warehouses/<int:warehouse_id>/inventory")
    def update_inventory(warehouse_id):
        warehouses = app.config["WAREHOUSES"]
        if warehouse_id >= len(warehouses):
            abort(404)

        try:
            quantity = float(request.form.get("quantity", ""))
        except ValueError:
            return render_template(
                "index.html",
                warehouses=warehouses,
                error="Enter a valid item quantity.",
            ), 400

        action = request.form.get("action")
        if not math.isfinite(quantity) or quantity <= 0:
            return render_template(
                "index.html",
                warehouses=warehouses,
                error="Enter a positive item quantity.",
            ), 400

        inventory = warehouses[warehouse_id]["inventory"]
        if action == "add":
            inventory.lisaa_varastoon(quantity)
        elif action == "remove":
            inventory.ota_varastosta(quantity)
        else:
            abort(400)

        return redirect(url_for("index"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
