# ohtuvarasto26
[![CI](https://github.com/pyjamaB/ohtuvarasto26/actions/workflows/main.yml/badge.svg)](https://github.com/pyjamaB/ohtuvarasto26/actions/workflows/main.yml)

[![codecov](https://codecov.io/gh/pyjamaB/ohtuvarasto26/graph/badge.svg?token=1UYHS8FF4Q)](https://codecov.io/gh/pyjamaB/ohtuvarasto26)

## Running the application

Install the dependencies and start the Flask server:

```sh
uv sync
uv run python src/index.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in a browser. Use the
form to create a warehouse with a name and positive volume. Each warehouse
shows its current inventory and capacity; enter a quantity to add items or
take items from that warehouse.

## Running the tests

Run the warehouse unit tests with:

```sh
uv run coverage run --branch -m pytest
```

Run the Robot Framework web-interface tests separately with:

```sh
uv run robot src/tests/warehouse.robot
```
