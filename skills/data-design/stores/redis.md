# Redis and Valkey

Fast, small, in memory. First decide which one it is, because the settings are opposite:

| Role | Settings | If it is empty tomorrow |
|---|---|---|
| **Cache** | A time limit on each key, and an eviction policy such as `allkeys-lfu` | Slow for a moment, nothing lost |
| **Truth**, such as sessions, limits, a queue | `noeviction`, saved to disk, a replica | Something is lost. Write what |

Never both in one instance: eviction then deletes the truth, or the cache fills the memory. With the append-only file and `everysec`, a crash can still lose about a second. If that is too much, the truth belongs in the database.

## Layout

- Keys are `<app>:<thing>:<id>:<part>`, such as `shop:cart:42:items`. Write the full list of patterns in the design: value type, example, who writes it, time limit, size.
- Put a version in the key or value, because old and new code run together.
- In a cluster, keys that change in one step share a hash tag: `cart:{42}:items`.
- Choose the type for the change: a hash for fields, a sorted set for a ranking, a stream for events. Not one big JSON text that two writers overwrite.

## Cases

| Case | Do | Avoid |
|---|---|---|
| Fill a cache | Read, on a miss load from the truth and store with a time limit. After a write: change the truth, then delete the key | Two writes that must agree. Always assume that it can be old |
| Many miss at once | One loads and the others wait, and time limits differ a little | All keys that end at the same moment |
| Limit or counter | One atomic command or script, with the time limit in the same step | `GET`, add, `SET`. `INCR` and later `EXPIRE`: a crash between them leaves it forever |
| Lock | `SET key <random> NX PX`, and release it only with the same random value. The store behind it also refuses an old holder | To trust the lock alone with money or data. A slow holder comes back after its time ended |
| Search over keys | An own index, or `SCAN` for a maintenance job | `KEYS` in production: it stops everyone |

Watch memory, evictions, the hit rate, keys without a time limit, and the biggest and hottest key.

Sources: [eviction](https://redis.io/docs/latest/develop/reference/eviction/), [persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/), [keys](https://redis.io/docs/latest/develop/using-commands/keyspace/), [locks](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/), [anti-patterns](https://redis.io/tutorials/redis-anti-patterns-every-developer-should-avoid/), [cache-aside](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside). Valkey and Redis differ since their split, so check each newer command in the docs of the one that runs.
