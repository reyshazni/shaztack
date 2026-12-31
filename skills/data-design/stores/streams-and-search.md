# Streams and search

Both are usually copies. The truth is somewhere else, and the design says how to build them again.

## Streams: Kafka, Pub/Sub and similar

- An event says what happened, in the past: `order_paid`, with its ID, time, version, and what a reader needs without asking back. It is a [public contract](../../go/principles/public-contract.md).
- Order exists only inside one partition, so the key is the thing whose events must stay in order, such as the order ID. More partitions later send a key to another place.
- A reader gets an event at least once. It remembers the ID, or the change is safe to repeat. "Exactly once" ends where Kafka ends.
- Publish through an outbox in the same transaction as the change. A write to the database and then to the broker loses events when the process dies between them.
- Say how long events stay, what a reader does that was away longer, and where an event goes that always fails.
- A few jobs in one service need no Kafka. A job library on the database is enough: [job queues](../../go/playbooks/job-queues.md).

## Search: Elasticsearch, OpenSearch and similar

- First try the text search of the database.
- Never the truth, and never where a permission is decided from old data. A new document can be found only after a moment, about a second by default.
- Write the fields and their types by hand. Fields that come from user input grow without end.
- Readers use an alias. A changed field needs a new index: build it beside the old one, compare, then move the alias.
- Write how it follows the truth, how late it can be, and the job that finds and repairs differences, deleted rows too.

Sources: [Kafka introduction](https://kafka.apache.org/intro) and [design](https://kafka.apache.org/41/design/design/), [transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html), Elasticsearch on [near real time](https://www.elastic.co/guide/en/elasticsearch/reference/8.19/near-real-time.html) and [too many fields](https://www.elastic.co/guide/en/elasticsearch/reference/8.19/mapping-explosion.html).
