"""Tests for the warehouse web interface."""

import unittest

from index import create_app


class TestWarehouseWebApp(unittest.TestCase):
    """Tests the warehouse routes and inventory updates."""

    def setUp(self):
        self.app = create_app()
        self.app.testing = True
        self.client = self.app.test_client()

    def test_lists_warehouses_and_inventory(self):
        self.client.post("/warehouses", data={"name": "Food", "volume": "20"})
        self.client.post(
            "/warehouses/0/inventory",
            data={"action": "add", "quantity": "7"},
        )
        self.client.post("/warehouses", data={"name": "Tools", "volume": "12"})

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Food", response.data)
        self.assertIn(b"Inventory: 7.0 / 20.0", response.data)
        self.assertIn(b"Tools", response.data)

    def test_can_add_and_take_items(self):
        self.client.post("/warehouses", data={"name": "Food", "volume": "20"})

        self.client.post(
            "/warehouses/0/inventory",
            data={"action": "add", "quantity": "8"},
        )
        self.client.post(
            "/warehouses/0/inventory",
            data={"action": "remove", "quantity": "3"},
        )

        inventory = self.app.config["WAREHOUSES"][0]["inventory"]
        self.assertEqual(inventory.saldo, 5)

    def test_rejects_invalid_warehouse_and_quantity(self):
        response = self.client.post(
            "/warehouses",
            data={"name": " ", "volume": "-1"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.app.config["WAREHOUSES"], [])

        self.client.post("/warehouses", data={"name": "Food", "volume": "20"})
        response = self.client.post(
            "/warehouses/0/inventory",
            data={"action": "add", "quantity": "not a number"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.app.config["WAREHOUSES"][0]["inventory"].saldo, 0)

    def test_unknown_warehouse_returns_not_found(self):
        response = self.client.post(
            "/warehouses/0/inventory",
            data={"action": "add", "quantity": "1"},
        )

        self.assertEqual(response.status_code, 404)
