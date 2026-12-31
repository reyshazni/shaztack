# Tables

Relational databases. The syntax is PostgreSQL. Checked in January 2027, when 19 was the newest version. Look at the installed one first, and read its docs for each feature that you use. For MySQL and others open their docs, because the rules differ.

## Method

1. One table for each thing, one for each relation of many to many. The relation often has facts of its own, such as a role or a date.
2. Every column depends on the key, the whole key, and nothing but the key. If changing one fact needs two rows, a table is missing.
3. Make each column `NOT NULL`, unless empty has one clear meaning that you can write down.
4. Write each rule from the facts as a constraint. Then name each constraint, because the name is in the error.
5. Copy a value only after a measurement. Exception: what was true at that moment, such as a price on an order, is a fact of its own.

## Cases

| Case | Do | Avoid, and why |
|---|---|---|
| A few fixed states | `text` with `CHECK (status IN (...))`. A lookup table if it has more facts or users add values | A database enum for a list that changes: a value cannot be removed. Several booleans: they allow states that do not exist |
| One of several parents | One nullable foreign key for each parent and `CHECK (num_nonnulls(a_id, b_id) = 1)`, or a table for each | `parent_type` with `parent_id`: no foreign key can protect it |
| Kinds with different columns | A table for each kind. A shared table only for what all have | One wide table where half is empty. Rows of name and value: no types, no required fields |
| Fields that customers invent | `jsonb` next to real columns, with a limit on its size | `jsonb` for what you filter, join or check. Make it a column |
| A list in a value | A table with a row for each | `"1,5,9"` in a text column |
| "Only one active" | `CREATE UNIQUE INDEX ... WHERE status = 'open'` | A check in the code: two requests pass at the same time |
| No overlap in time | A range with `PRIMARY KEY (room, during WITHOUT OVERLAPS)` from version 18, `EXCLUDE` before | From and until in two columns with a check in the code |
| Unique, but may be empty | `UNIQUE NULLS NOT DISTINCT` if only one empty value is allowed | To expect that `UNIQUE` stops two empty values. It does not |
| Tree | `parent_id` with a recursive query | A path or a level that must be corrected by hand when something moves |
| Delete | Really delete, and keep the old row in a history table if someone needs it. `status = 'closed'` if the thing lives on | `deleted_at` everywhere: each query must remember it, and foreign keys no longer protect |
| History, audit | A table that only grows: who, when, what, old and new. The current state stays in its own table | To guess the past from `updated_at` |
| Many customers in one database | `tenant_id NOT NULL` in each table, first in the key and in each foreign key: `FOREIGN KEY (tenant_id, project_id)`. Row level security as the second lock, tested with the role of the app, because the owner of a table passes it | A schema or a database for each customer without a legal or a size reason. An index without the tenant |
| A total that many change | Insert small changes, and add them up in a job | One row that everyone updates: they wait for each other |
| Work to do | The outbox or a job library, as [job queues](../../go/playbooks/job-queues.md) says | A status that several writers set |
| Money, time, text | Whole cents or `numeric` with the currency, `timestamptz`, `text` with a `CHECK` on its length | `float`, `money`, `timestamp` without zone, `char(n)` |
| A file or a big blob | [Object storage](object-storage.md), and the key in the table | Megabytes in a row |

## ID

| Choice | Take it when | Price |
|---|---|---|
| `bigint GENERATED ALWAYS AS IDENTITY` | One database makes the rows, and the ID stays inside | Outside it shows how many there are, and invites to try the next one. JavaScript loses digits above 2^53, so send it as text |
| UUIDv7, `uuidv7()` from version 18 | Rows are made in several places, or callers see the ID | Twice the size. It shows when it was made |
| UUIDv4 | Nobody may learn when it was made | Inserts land all over the index, which gets bigger and slower |
| A natural key | It is given from outside, never changes and never comes back, such as a country code | If it does change, each table changes with it |
| `bigint` inside, UUID outside | Many joins, and an ID that callers see | Two IDs, and someone will mix them |

The type that the repo uses already wins, unless a fact says no. Never a random string as `text`, and not `serial`.

## Relations and indexes

- Each relation is a foreign key with a chosen `ON DELETE`: `RESTRICT` if you are not sure, `CASCADE` only for parts that cannot live alone.
- PostgreSQL makes no index for the side that points. Add it if parents are deleted or joined.
- An index has the columns with `=` first, then the sort or the range. Each one names its query, because each one makes writes slower. One without a query goes.
- A partial index for the small part that is asked all the time, such as open orders.
- A list that people see ends its sort with a unique column: `created_at DESC, id DESC`. Without it, a row can come twice or never between pages.
- Pages use a cursor on the sort columns, `WHERE (created_at, id) < ($1, $2)`. `OFFSET` reads everything before the page.
- Partitions only if a number asks for them, such as a table bigger than the memory, or old data that is dropped by month. The partition key must be in each unique constraint.

## Change without a stop

1. **Add, fill, switch, remove**, each in its own deploy, because the old and the new code run together for a while.
2. Set `lock_timeout`. A migration that waits for a lock makes everyone behind it wait too.
3. `CREATE INDEX CONCURRENTLY` on a live table, outside a transaction. If it fails, it leaves an invalid index: drop it.
4. Add a `CHECK`, a foreign key, and from version 18 `NOT NULL`, first as `NOT VALID`. Then `VALIDATE CONSTRAINT` in a second transaction.
5. Fill old rows in small parts that can run twice.
6. Never rename in place, never change a type of a big table in place. Add a new column.
7. A dropped column does not come back with a revert. Say what is lost.

## New in the last versions

- **18:** `uuidv7()`, `WITHOUT OVERLAPS` with foreign keys over time, `NOT NULL ... NOT VALID`, generated columns that are computed when read (now the default), `OLD` and `NEW` in `RETURNING`. An index can sometimes help without its first column. Do not design for that.
- **19:** `INSERT ... ON CONFLICT DO SELECT` returns the row that exists, good for a repeated request. `REPACK (CONCURRENTLY)` rebuilds a bloated table without a stop.
- 14 gets no more repairs since November 2026.

## Sources

PostgreSQL: [constraints](https://www.postgresql.org/docs/current/ddl-constraints.html), [JSON](https://www.postgresql.org/docs/current/datatype-json.html), [enum](https://www.postgresql.org/docs/current/datatype-enum.html), [row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html), [partitions](https://www.postgresql.org/docs/current/ddl-partitioning.html), [indexes](https://www.postgresql.org/docs/current/indexes.html), [LIMIT](https://www.postgresql.org/docs/current/queries-limit.html), [ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html), release notes of [18](https://www.postgresql.org/docs/18/release-18.html) and [19](https://www.postgresql.org/docs/19/release-19.html), [Don't Do This](https://wiki.postgresql.org/wiki/Don%27t_Do_This). GitLab on [polymorphic associations](https://docs.gitlab.com/development/database/polymorphic_associations/), [one table for many kinds](https://docs.gitlab.com/development/database/single_table_inheritance/), [serialized data](https://docs.gitlab.com/development/database/serializing_data/) and [access patterns](https://docs.gitlab.com/development/database/layout_and_access_patterns/). *SQL Antipatterns* by Bill Karwin for the names of many cases. [Soft deletion](https://brandur.org/soft-deletion) by Brandur Leach. [RFC 9562](https://www.rfc-editor.org/rfc/rfc9562) for UUIDs. [No offset](https://use-the-index-luke.com/no-offset) by Markus Winand. [Tenants](https://encore.dev/articles/multi-tenant-database-design), an article and not a standard.
