# Public Contract

For what others call or read and you cannot change with them: an API, an event, a CLI, a file format, a library, a metric.

- Say for each change if it adds or breaks. To add an optional field or a new endpoint is safe. To remove, rename or move a field, change its type or a default, or refuse what passed before, breaks someone.
- An ugly name is no reason to break. If you must break, serve the old and the new side by side, name who moves and until when, and look at the use before you remove the old one. This is a one-way door.
- Show it with a tool that compares the old and the new schema, if the project has one, such as `oasdiff` or `buf breaking`. Otherwise run an old client or an old request against the new code.
- A request that does something takes a key from the caller, so that a second try does it only once.
- A list that can grow has pages from the first day, with a cursor.
- An error says what was wrong and what to do, with a stable code. Callers never have to read the text.
