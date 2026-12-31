# Job queues

For work that runs as several jobs, with River, Asynq, Temporal or an own `jobs` table. These mistakes stand between the jobs, so nobody sees them inside one worker. First write the chain of one operation: entry, each job, end.

| Mistake | How it shows | Repair |
|---|---|---|
| Many writers of one status | Handlers, workers and repair jobs all set it | One place holds the allowed steps and writes `... WHERE id = $1 AND status = $from`. Workers return a result |
| Step done and next job in two transactions | A crash between them leaves work that looks done and never goes on | One transaction for the status and the next job |
| A step that cannot run twice | A second try commits, pays or reserves again | Look first if it is done, and give outside calls a key that makes a repeat harmless |
| Errors used for waiting | "Not ready yet" is a failure, and several time limits overlap | Run again later without a failure, and keep one deadline in one place |
| Another way for recovery | Retry by hand, cleanup and rollback each build the job in their own way | One function to go on, one to undo, and every end goes through them |
| The order in several tables | A name, a kind and an option must agree | One list of steps for each kind of operation, and the rest comes from it |
| No name for the operation | Nobody can answer "where is it, and why does it wait?" | The ID of the operation in each job and each log line |
| A lost status | `_ = store.UpdateStatus(...)` | Return the error, so that the queue tries again |

Most queues run a job at least once, not exactly once, and a unique job stops only a second insert. Read this in the docs of the installed version, such as [River](https://riverqueue.com/docs/transactional-enqueueing).

Most repairs here change behavior. They are a feature or a bug fix with a design, not a refactoring.
