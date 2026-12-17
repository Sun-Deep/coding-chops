# Script

Status: written 14 Dec 2026 for Tuesday 15 Dec at 8:00 AM Kathmandu; the creator chose to keep it at about 55 seconds the same day.

First episode with Pip and Mochi, replacing Moose and Bean (no names are spoken, so the take was kept). The set is the shop floor of a small online store: a packing table with a laptop and receipt printer, a conveyor to a roll-up door, shelves of stock. The code card sits above them, as in VR85 and VR89.

The shape, checked against the last two episodes. VR89 opened on Bean's confession after the damage, Moose found the character, a second disaster landed on top, and it ended on a habit and a dreaded question. VR88 was a race between two ways of searching. This one opens on Bean proud of a one-line speed-up. The printer proves him wrong in the second line, before anyone explains anything. Then a guess the viewer is likely to share ("Which is obviously no") gets corrected. It ends on the cost nobody can undo: the order already shipped.

Every result is from `runs/node-01.json` (Node 22.14.0).

## Copy for ElevenLabs

```text
Bean: I made checkout faster. If something is free, it skips the payment page, and it only took one line.
Moose: Then why did someone just buy a mechanical keyboard and pay nothing?
Bean: It can't be free. Oh no, the price service went down a minute ago.
Moose: So the price arrived as empty text, and your line asked whether empty text equals zero.
Bean: Which is obviously no.
Moose: With two equals signs, JavaScript turns both sides into numbers first, and empty text becomes zero, so it said yes.
Bean: So every order with a missing price went out free?
Moose: Every one. Three equals signs never convert anything, so text is never equal to a number, and the check says no.
Bean: Then I'll add one more equals sign, and we're safe.
Moose: Safer. But a missing price should stop the order, not decide it.
Bean: Can we ask him to send the keyboard back?
Moose: You can write that email.
```

About 150 words, so about 55 to 60 seconds with the pauses.

## On screen

- The code card, typed at a person's pace:

  ```js
  // checkout.js
  if (order.price == 0) {
    skipPayment(order);
  }
  ```

- The receipt printer prints `mechanical keyboard  PAID: skipped`.
- The checkable moment, the largest thing in the frame while Moose explains: `"" == 0` → `true`, then `"" === 0` → `false`.
- The fix on the card: `==` becomes `===`.

## Facts that must stay exact

- `"" == 0`, `" " == 0`, `"0" == 0` and `"0.00" == 0` are all `true`, because `==` converts the text with `Number()`, and `Number("")` is `0`.
- `"" === 0` is `false`. `===` never converts, so a string is never equal to a number.
- `null == 0` is `false`, so the story's price is empty text, not `null`.
- With `==`, the order with price `""` skips payment. With `===` it goes to payment.
- `===` alone leaves a gap. A free item whose price arrives as the text `"0"` now goes to payment too, which is why Moose says a missing price should stop the order.
