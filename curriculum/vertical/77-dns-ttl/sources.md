# Sources

No incident is claimed. What has to be true:

- A recursive resolver caches an answer for the TTL given with it and answers from the cache until it expires (RFC 1034 section 4.3.2 and RFC 1035 section 3.2.1 on TTL; RFC 2181 section 8). Measured with unbound.
- Changing the record or its TTL at the authoritative server does not change copies already cached. Only a resolver's operator can flush its cache.
- "DNS propagation" is caches expiring, not an update being pushed out.
- The usual migration advice is to lower the TTL at least one old TTL before the move, then move, then raise it again.
