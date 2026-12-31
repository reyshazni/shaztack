# System Design

For a choice about data, services, storage or infrastructure.

- **Numbers first.** Requests per second for reads and writes, data size and growth, how long data is useful, the slowest answer that users accept, the budget. The number often decides alone.
- **Attack the crux.** Find the part that is most risky or most uncertain, and settle it first with a small run. If it cannot work, you want to know today.
- **Each choice is a trade.** Name what you give up (exactness, freshness, consistency, durability) and what you get. Write the limit of the loss, and a metric that shows it. A queue that drops when it is full, without a metric, looks healthy.
- **Boring first.** Each new tool must be learned, repaired at night and upgraded. Take what the platform gives for retries, timeouts, traces and health. A complex system that works grew from a simple one that worked.

## State

- One service owns the writes of a table. The others ask it.
- Choose storage from how data is read and written, and from what the team can operate. Name the product last. The key follows the most frequent read.
- Before a cache, repair the query or add the index. A cache is new state that can be wrong, so give it a limit for its age.
- For data that is read far more than it changes, build a new copy beside the old one and swap it in one step. Readers need no lock.
- Prefer a direct call to an event, because the failure stays visible. An event fits when the sender does not care who reads it.

## Failure

- Decide for each feature what happens when a part that it needs is down. Access checks refuse. A rate limiter lets through.
- When you refuse something, log the condition that caused it.
- Look at the slowest 1 and 5 percent, never only at the average.
