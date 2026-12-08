# Understanding check

Ticked only by the creator.

- [ ] Say why an OR in a JOIN's ON clause made Postgres check every order against every customer here, and what the missing index on email had to do with it.
- [ ] Say why splitting it into two joins with UNION ALL is fast, and why the second half needs `WHERE o.customer_id IS NULL`.
- [ ] Say why it was instant on a laptop and six minutes in the shop.
