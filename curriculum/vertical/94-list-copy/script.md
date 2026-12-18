# Script

Status: approved by the creator 17 Dec 2026, for Saturday 19 Dec at 8:00 AM Kathmandu. In the ElevenLabs copy, todo is spelled to-do so the voice says it as one word in English; the captions show `todo`.

Pip and Mochi run a New York pizzeria at night. Twelve delivery orders are on one paper list, and the riders are waiting outside. Pip wanted his own list to cross pizzas off as he baked them, so he wrote `todo = orders`. That is not a copy. Both names point at the same list, so every pizza he crossed off also came off Mochi's, and the delivery board is empty a minute before the riders leave.

The shape, checked against the last two episodes. VR92 opened on a calm mismatch (the jar against the report), Pip blamed a seagull, then found the copied rows himself. VR93 was a narrated docu-drama. This one opens on a deadline: one minute, twelve hot pizzas, no addresses. Pip's defence is the guess most viewers share ("I made a copy"). His fix makes it worse, because copying back from his list copies from the same empty list. The ending is a cost that can't be undone tonight.

The first 6 seconds: Mochi's first line runs about 6.5 s and ends on a question that isn't answered until 0:15, while the board blanks line by line behind them. Nothing on screen is still: the oven fire moves, Pip slides the last pizza out, the riders' scooters idle in the rain outside.

Every result is from `runs/python-01.json` (Python 3.15.0).

## Copy for ElevenLabs

```text
Mochi: Pip, the riders leave in one minute with twelve pizzas, and the delivery board just went blank. Where are they going?
Pip: That's not my fault, I never touched your list. I made my own copy and crossed off each pizza as it went in the oven.
Mochi: Your copy is one line, Pip. To-do equals orders.
Pip: Exactly, that's a copy.
Mochi: No, in Python that just clips a second name tag onto the same list, so every pizza you crossed off yours came off mine.
Pip: Fine, then I'll copy the orders back from my list.
Mochi: Your list is my list, Pip, and they're both empty.
Pip: But all the addresses were on there!
Mochi: They were. Next time write orders dot copy, which makes a real second list, so crossing yours off leaves mine alone.
Pip: And the twelve pizzas?
Mochi: Start knocking on doors and asking who ordered pepperoni.
```

About 145 words, so about 50 seconds with the pauses.

## On screen

- The code card, top of frame, typed at a person's pace while Pip defends it:

  ```python
  # kitchen.py
  todo = orders          # my own copy
  def bake(pizza):
      oven.put(pizza)
      todo.remove(pizza)
  ```

  Status pill under it: `orders: 0 left`, red, from frame 0.

- The checkable moment, the largest thing in the frame while Mochi explains, typed in a Python prompt:

  ```text
  >>> todo = orders
  >>> todo.remove("pepperoni")
  >>> orders
  ['margherita', 'veggie']
  ```

  `orders` started as `['pepperoni', 'margherita', 'veggie']`, shown on the line above, so the viewer sees pepperoni gone from the list nobody touched.

- The fix on the card: `todo = orders` becomes `todo = orders.copy()`, and the pill reads `orders: 12 left`.

- In the room, the idea is one physical object: a single paper order list on the ticket rail with two name tags clipped to it, `orders` in Mochi's hand and `todo` in Pip's. Each time Pip crosses a line on "his" list, the same line disappears from the lit delivery board behind the counter. On "copy back", Pip lifts the todo tag and finds the same blank sheet underneath. On "orders dot copy", the receipt printer feeds out a second sheet and the todo tag jumps onto it.

## Facts that must stay exact

- `todo = orders` makes no new list. `todo is orders` is `True`, so removing all twelve pizzas from `todo` leaves `orders` with 0.
- `orders.copy()`, `list(orders)` and `orders[:]` each make a new list. With any of them `todo is orders` is `False`, and `orders` keeps all 12.
- Copying back from `todo` can't help, because `todo` is the same list, already empty.
- `.copy()` is a shallow copy. That is enough here because each order is a string. The script doesn't mention nested lists.
- Four of the twelve orders are pepperoni, which is why the last line works.
