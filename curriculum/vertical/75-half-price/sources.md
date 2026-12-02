# Sources

No incident is claimed. The shop, Egg, Potato, the catalogue, the 41 orders and the backup are made up. What has to be true is the mechanism:

- In SQL, AND has higher precedence than OR, so `a OR b AND c` means `a OR (b AND c)`. The SQL standard's grammar puts AND (boolean term) below OR (boolean value expression), and PostgreSQL's documentation lists AND above OR in its operator precedence table. MySQL, SQL Server, SQLite and Oracle do the same. We only measured PostgreSQL 15.13, and only PostgreSQL's output is on screen.
- `EXPLAIN` prints the condition with the brackets the planner reads, which is how the screen shows where Postgres put them.
- `SET price = price * 0.5` is applied to whatever the price is when it runs, so running it twice halves twice.
- An `UPDATE ... FROM` another table, joined on the key, puts each changed row back to its copied value.

All of these are measured in `runs/sale-01.json` except the cross-database claim and the standard's grammar, which are documented behaviour and not shown on screen.
