# Sources

No incident is claimed. The shop, Egg, Potato, the boss, the investors and the orders are made up. What has to be true:

- A date literal compared with a `timestamp` is cast to a timestamp at 00:00:00. PostgreSQL documents this in its date/time input rules; the run shows `'2026-11-30'::timestamp` is `2026-11-30 00:00:00`.
- `x BETWEEN a AND b` is `x >= a AND x <= b`, both ends included (PostgreSQL's comparison operators documentation, and the SQL standard).
- PostgreSQL's `timestamp` keeps microseconds, so values after 23:59:59 and before midnight exist.
- Cyber Monday 2026 was Monday 30 November, the Monday after US Thanksgiving (26 November 2026).

The behaviour is the same in MySQL and SQL Server for datetime columns with fractional seconds; only PostgreSQL 15.13 was measured and shown.
