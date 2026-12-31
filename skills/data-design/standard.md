# The standard for stored data

For every kind of store. `flow.py` needs one line for each rule, with its name, under `## Standard` in `data.md`. "Not met" is an answer if the reason is good, and the user sees it.

## Meaning

Each table, key or object is one thing, and one sentence without "and" says what one of it is. Names are the words of the user, the same everywhere, with the unit: `size_bytes`, `amount_cents`.

Bad sign: a `type` column that decides which other columns count, a `data` or `misc` field.

## One truth

Each fact is stored once, and one place wins. Everything else is a copy: a cache, a search index, a total. For each copy write where it comes from, how old it can be, and the command that builds it again.

Bad sign: two places that both accept a write of the same fact.

## Owner

One service writes it. The others ask that service, or get its events. Nobody reads the tables of another service, because then each change of a column breaks someone unknown.

## Rules

What must never happen is refused by the store: a constraint, a unique key, a write that applies only if nothing changed. Code that looks first and writes then fails when two run together. If the store cannot hold a rule, name the one place in the code and the job that finds violations.

## Identity

Each thing has a key that never changes and never comes back for something else. An email, a name or a phone number is not one. Say who makes the key, what it shows to others, and how a repeated request finds the first result. Knowing an ID is never a permission.

## Time

Say what happens to the past: overwritten, or kept with from and until. Keep what was true at that moment, such as the price on an order. Store a moment with its time zone. Say what "deleted" means, and when it is really gone.

## Growth

Name what grows without end and what stops it: a time limit, an archive, a partition that is dropped. Name the biggest single record, list or customer, and the key that gets the most traffic.

## Two writes

Two stores never change in one step. For each such pair say the order, what is left when the process dies between them, and who repairs it. The usual answer: write the truth first, with a row that says what is still to do (an outbox), and make the second write safe to repeat.

## Loss

How much may be lost, in minutes, and how long the restore may take. A backup that nobody restored is a hope. What can be built again from the truth needs no backup, only the command.

## Down

What each caller does when the store is slow or gone: a time limit, then refuse, or go on without it. A lost cache must not bring down the truth behind it.

## Access

Which data is personal or secret, who can read it, and how one person is deleted everywhere, copies and backups too. With several customers in one store: what stops one from seeing the other, when a developer forgets the filter?

## Change

How the shape changes while the old and the new code run together, how a reader knows which form it has, and how to go back.

## Right store

Start with the store that the team already runs. A new one needs a number or a rule that the old one cannot meet, shown by a run, and someone who upgrades it, watches it and repairs it at night. PostgreSQL also does queues, documents and text search well enough for a long time.

## Sources

[Database normalization](https://learn.microsoft.com/en-us/office/troubleshoot/access/database-normalization-description), [database per service](https://microservices.io/patterns/data/database-per-service.html), [transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html), [data integrity](https://sre.google/sre-book/data-integrity/) in the SRE book, [data store decisions](https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/data-store-decision-tree).
