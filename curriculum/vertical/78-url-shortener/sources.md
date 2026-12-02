# Sources

- RFC 9110 (HTTP Semantics), 15.4.2: 301 responses are cacheable by default; 15.4.3: 302 is not cached unless explicit freshness information says so. Browsers do cache 301s, so later clicks can skip the shortener.
- The base-62 alphabet and counter approach, ID blocks per server (sometimes called range or hi/lo allocation), and the 301/302 trade-off are the standard answers in system design interview guides for this question; the numbers here are our own.
- Truncated hashes collide by the birthday bound: with 16⁷ = 268,435,456 codes, clashes start after roughly the square root of that, about 16,000 links. Our run's first clash at 27,331 is in that range.
