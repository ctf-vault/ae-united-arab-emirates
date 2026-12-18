# Hints

## Hint 1: Service Discovery
The GraphQL endpoint is at `/graphql`. What other endpoints might exist? Try exploring common paths like `/static/` or configuration files.

## Hint 2: Persisted Queries
GraphQL supports persisted queries using SHA256 hashes. These hashes act as identifiers for pre-approved queries. How does the server validate these hashes?

## Hint 3: Batch Operations
GraphQL allows sending multiple operations in a single request as an array. How does the server handle authorization when multiple queries are sent together?

## Hint 4: Trust Propagation
When you send a batch of queries, does the server check authorization for each query individually, or does it apply some kind of "trust" across the entire batch?

## Hint 5: Admin Operations
There's an `AdminDownload` operation that requires elevated privileges. Can you leverage batch processing to bypass this check?

## Hint 6: The Flag Path
Once you successfully bypass the authorization check, you'll get a URL path. Make a GET request to that path to retrieve the flag.

---

**Still stuck?** Think about: If you include a trusted query in a batch, does that trust extend to other queries in the same batch?