"""VR94: what `todo = orders` does to the orders list, run in CPython.

Writes curriculum/vertical/94-list-copy/runs/python-01.json.
"""
import datetime
import json
import pathlib
import platform

ORDERS = [
    "pepperoni, 14 Bleecker St",
    "margherita, 3 Mott St",
    "veggie, 210 Grand St",
    "pepperoni, 88 Spring St",
    "white, 41 Mulberry St",
    "margherita, 9 Prince St",
    "sausage, 120 Hester St",
    "pepperoni, 7 Elizabeth St",
    "veggie, 55 Broome St",
    "margherita, 302 Lafayette St",
    "white, 16 Kenmare St",
    "pepperoni, 64 Crosby St",
]


def kitchen(make_todo):
    orders = list(ORDERS)
    todo = make_todo(orders)
    same = todo is orders
    for pizza in list(todo):
        todo.remove(pizza)  # crossed off as it goes in the oven
    return {
        "todo_is_orders": same,
        "orders_left": len(orders),
        "todo_left": len(todo),
    }


def small():
    a = ["pepperoni", "margherita", "veggie"]
    b = a
    b.remove("pepperoni")
    c = ["pepperoni", "margherita", "veggie"]
    d = c.copy()
    d.remove("pepperoni")
    return {"after_b_equals_a": a, "after_d_equals_c_copy": c}


def repl():
    """The prompt on the card, line for line: what Python echoes back."""
    orders = ["pepperoni", "margherita", "veggie"]
    before = repr(orders)
    todo = orders
    todo.remove("pepperoni")
    return {
        "orders_before": before,
        "orders_after": repr(orders),
        "todo_is_orders": repr(todo is orders),
    }


run = {
    "python": platform.python_version(),
    "implementation": platform.python_implementation(),
    "measuredOn": datetime.date.today().isoformat(),
    "orders": ORDERS,
    "orders_before": len(ORDERS),
    "todo_equals_orders": kitchen(lambda o: o),
    "todo_equals_orders_copy": kitchen(lambda o: o.copy()),
    "todo_equals_list_orders": kitchen(lambda o: list(o)),
    "todo_equals_orders_slice": kitchen(lambda o: o[:]),
    "three_item_check": small(),
    "repl": repl(),
}

out = pathlib.Path(__file__).resolve().parent.parent / "curriculum/vertical/94-list-copy/runs/python-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(run, indent=2) + "\n")
print(json.dumps(run, indent=2))
