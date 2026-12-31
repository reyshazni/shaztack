# Documents and key-value

MongoDB, DynamoDB, Cassandra, Bigtable and similar. Here the questions come first: a table can answer a new question later with a join, these often cannot.

**Take one only if** the list of questions is known and short, and a run shows what PostgreSQL cannot do: writes on many machines, a size beyond one machine, or a service without an operator. "The shape is flexible" is no reason, because the shape then lives in all readers.

## Layout

- Write each question with its key: "all orders of a customer, newest first: `CUSTOMER#42`, sorted by `ORDER#<time>#<id>`". A question that needs a full scan is not answered.
- **Partition key:** many different values, traffic spread over them, and in the most frequent question. Not a date, a status or a counter. Then compute the biggest and the hottest one, not the average.
- **Together or apart?** Together if it is read and changed as one and has a limit, such as the lines of an order. Apart if it grows without end, is changed alone, or belongs to several.
- A `version` field in each document, and a schema check in the store if it has one, such as `$jsonSchema`.

## Traps

| Trap | Instead |
|---|---|
| A list in a document that grows forever | Own documents, or parts of a fixed size. MongoDB ends at 16 MB, DynamoDB at 400 KB for each item |
| Relations rebuilt in the code with many reads | Use a relational database, or store the copy on purpose with its owner |
| A copied name in thousands of documents | Copy only what never changes or may be old, and write who updates it |
| Read, change, write back | A write with a condition on the version |
| To read your own write from a second index or a replica | Global indexes of DynamoDB are updated later. Read from the main table |
| One collection for each customer | One collection with the customer in the key |
| An index for each wish | Each one costs a write. Only for a written question |

Sources: DynamoDB on [design](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-general-nosql-design.html), [partition keys](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-design.html) and [second indexes](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GSI.html). MongoDB on [embedding](https://www.mongodb.com/docs/manual/data-modeling/concepts/embedding-vs-references/), [anti-patterns](https://www.mongodb.com/docs/manual/data-modeling/design-antipatterns/) and [shard keys](https://www.mongodb.com/docs/manual/core/sharding-choose-a-shard-key/).
