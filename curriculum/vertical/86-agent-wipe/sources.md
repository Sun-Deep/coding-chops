# Sources

- `TRUNCATE ... CASCADE` empties the named table and every table with a foreign key to it, without scanning rows, which is why it takes milliseconds whatever the table size. Postgres announces the cascade with a NOTICE, as in our run.
- A role granted only SELECT cannot TRUNCATE or DELETE: `permission denied for table`. Least privilege for an automated client is the standard advice in the PostgreSQL docs on roles and privileges.
- A coding agent deleting a production database made US tech news in July 2025. The reel tells our own story and names no company.
