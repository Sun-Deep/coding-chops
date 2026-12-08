# Sources

- PostgreSQL can only use a hash join or merge join when the join condition has an equality it can hash or sort on. A condition that is an OR of two equalities is neither, so without usable indexes the planner falls back to a nested loop that evaluates the whole OR for every pair. Our plans show it: `Join Filter: ((o.customer_id = c.id) OR (o.email = c.email))` under a Nested Loop.
- With an index on both sides of the OR, the planner can probe both per outer row and combine them with BitmapOr. Our run measures that case too (129 ms).
- UNION ALL of the two single-key joins, with the second restricted to orders that have no customer_id, returns the same rows here because every order is either a member order or a guest order. Checked row by row in the run.
