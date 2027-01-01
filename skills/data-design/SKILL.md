---
name: data-design
description: "Designs what is stored and where: database schema, tables, keys and ID type, constraints, relations, sort order, indexes, and the choice and layout of PostgreSQL, Redis, object storage, NoSQL, streams and search. Two designs compete in the arena, must meet one standard, are tried on a real store, and the user decides from a drawing. Use for /shaztack:data-design, 'design the schema', 'which ID type', 'which database', or any change of stored data."
---

# Data design

Code can be replaced in a day. Data stays, and other systems keep its IDs. So a person decides here, from a drawing and with proof.

Stored data is everything that outlives the process: tables, Redis keys, files in a bucket, documents, events, a search index, and what another service keeps for us.

`flow.py` reads the line `Data:` in `.shaztack/<task>/design.md`:

| Line | When | What it needs |
|---|---|---|
| `Data: none` | Nothing that is stored changes | Nothing more |
| `Data: two-way, <what>` | An index, a new column that may be empty, a cache that can be deleted at any time | Facts and a measurement |
| `Data: one-way, <what>` | A new project, table or store, the form of an ID or a key, what is unique, a relation, a sort order or cursor that callers see, a tenant or partition key, or anything that removes or rewrites data | All of the steps below |

If you are not sure, it is one-way. The arena replaces an RFC for this choice: write `No RFC: the data arena settled it` when the data is the only one-way door. Without a task, use a folder in `.shaztack/` for the same notes.

Work in `.shaztack/<task>/data.md`. First read what exists: the schema, its naming and ID type, the stores in use and their installed versions.

## 1. Facts

Before any table or store, write under `## Facts`:

- **Things:** each thing in the words of the user, one sentence on what one of it is, and what makes two of them the same one.
- **Relations:** "a cart has many items, an item is in one cart". Say it in both directions.
- **Life:** the states of each thing, who changes it, what happens when it is deleted, and if someone needs the past.
- **Rules that must always be true**, such as "one open order for each cart".
- **Numbers:** how many now and in two years, writes per second, how long it is kept, how much may be lost. Mark each one as measured, from the user, or assumed.
- **Reads and writes that matter:** who asks, by what, in which order, how often.

Ask the user what can change the design, in one message.

## 2. Two designs

Only for one-way. Read [the standard](standard.md) and the page of each store in question: [tables](stores/tables.md), [Redis](stores/redis.md), [object storage](stores/object-storage.md), [documents and key-value](stores/nosql.md), [streams and search](stores/streams-and-search.md). Then run the **arena** skill with two runners. Both get the facts and these files. Their starting points differ, so that the designs do too:

- **A** starts from the things and the rules: what is each fact, where does it live once, what must never be possible.
- **B** starts from the reads, the writes and the numbers: what is asked most, what grows most.

Each one delivers the drawing, the real DDL or the layout of the keys, one example of each record with values, an answer to each rule of the standard, the three likely later changes with their price, and its worst weakness. Write both under `## Designs`, short, with the path to the files.

## 3. Try it

Start the same version of the store, as the repo does it or in a new container. Never use production or a shared store. Write under `## Measured`, each with its command and result:

1. **Break each rule.** Try to store what must never be possible, also with two sessions at the same time. The store refuses it, or the design says who does.
2. **Fill it** with the size of two years and the real shape: one big customer, many small ones, equal times, empty values. If you take less, say why that is enough. A tiny table proves nothing about speed.
3. **Run each read and write that matters**, for the big customer and a small one. For SQL use `ANALYZE` and then `EXPLAIN (ANALYZE, BUFFERS)`: rows read, rows back, index, time.
4. **Change it.** For data that exists, run the migration while another session reads and writes, and note how long it waits. For a new schema, build one of the likely later changes.

For a two-way change, only the parts that it touches, before and after.

## 4. Judge

Only for one-way. The judge of the arena gets the facts, both designs and the results, without who made them. It names the base, what to take from the other one, and what no run shows. Write it under `## Judge`. Then write under `## Standard` one line for each rule of the final design: `<Rule>: <how it is met>`, or `<Rule>: not met, <why, and what it costs>`. Try again what the merge changed.

## 5. The user decides

Add `## Data` to `design.md`. `flow.py` puts it on [the page](../go/templates/task.md) right after the input and output, because the rest follows from it. The drawing comes first, made and checked with `diagram`:

```
┌────────────────────────┐        ┌────────────────────────────┐
│ carts                  │        │ items                      │
├────────────────────────┤        ├────────────────────────────┤
│ PK id          uuidv7  │ 1    n │ PK (cart_id, product_id)   │
│    customer_id bigint  │◀───────┤ FK cart_id      not null   │
│    status  open, paid  │        │    quantity int  above 0   │
└────────────────────────┘        └────────────────────────────┘
  only one open cart for each customer: unique (customer_id) where open
```

- Show each table or key with its key, its relations and the columns that matter. Mark what is new or gone. With more than one store, draw where each fact lives and which one is only a copy. More than six boxes: one drawing for each area.
- One example row or object of each, with real values.
- A table: each main choice (ID, relations, delete, tenant, store), what we take, why, and what is hard to change later.
- The rules that the store itself holds, and the ones that only the code holds.
- What is not met in the standard, and each assumed number with what changes if it is wrong.
- The migration and the way back, if data exists. The other design, and why it lost.

In a new project, show this part and ask about it before you work out the rest of the page. The question at the end is the choice that hurts most later. A yes to the whole page still comes at the end.

## After the build

The design was tried by hand. The code may do something else. On the last commit, write under `## Data as built` in `review.md`: the real schema compared with the approved drawing, the migration forward and back on a filled store, and the plan of each important query as the code really sends it. For the [faults](../go/playbooks/break.md), remove a constraint or the last sort column: a test must see it.
