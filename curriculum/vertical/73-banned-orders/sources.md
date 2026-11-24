# Sources

No incident is claimed. The shop, the people, the twelve users, March and the 2 AM job are made up. What has to be true is the mechanism, and it is standard SQL:

- A column name in a subquery is resolved against the subquery's own FROM first, then against each enclosing query in turn. If `banned_users` has no `user_id`, the `user_id` in `(SELECT user_id FROM banned_users)` is the outer table's column, and the subquery is correlated. The SQL standard's scoping rules say so, and PostgreSQL, MySQL, SQL Server, SQLite and Oracle all behave this way. We only measured PostgreSQL 15.13.
- `x IN (empty set)` is false, so the statement deletes nothing while the subquery's table is empty, and every row with a non-null `user_id` once it has a row.
- Inside an explicit transaction, a DELETE can be undone with ROLLBACK. A script run by `psql -f` without BEGIN runs each statement in its own transaction, which commits as it finishes.
- After an error inside a transaction, PostgreSQL refuses further commands until ROLLBACK; psql shows this with `!` in the prompt.
- Qualifying columns with table aliases (`b.id`) turns a missing column into an error rather than a silent outer reference.

All of these are measured in `runs/subquery-01.json`, except the cross-database claim and the `-f` behaviour, which are documented behaviour and not shown on screen.
