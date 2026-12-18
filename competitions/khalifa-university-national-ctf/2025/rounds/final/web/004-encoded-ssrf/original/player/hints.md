**Hint 1:** The `/proxy` endpoint accepts a `path` parameter. Try accessing different paths through it.

**Hint 2:** Notice how `/admin/*` endpoints are blocked when accessed directly. Can the proxy help you reach them?

**Hint 3:** Look for patterns in how the application handles URL paths. What if you could control internal routing?

**Hint 4:** Some endpoints might accept query parameters. The `/admin/sign` endpoint looks interesting...

**Hint 5:** Once you get a signed URL, you'll need to store it somewhere. Check what other endpoints exist for caching.

**Hint 6:** Cache systems often have variants. Headers like `X-Preview` might reveal different cached content.