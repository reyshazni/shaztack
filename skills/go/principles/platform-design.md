# Platform Design

For something that other teams build on. Check the design against all four. If you give one up on purpose, write the price and the reason.

1. **Easy to operate** by the team that keeps it, not by the one that built it. Few parts, known failures, one place to look at 3 in the morning. One system that does two jobs well enough beats two perfect ones.
2. **Easy to use** by people who do not know the platform. The normal way works without a ticket, cluster knowledge or a guide. If the start needs a person who explains it, the interface is the bug.
3. **Cheap, and fast to deliver.** Know the cost of one unit, such as one model or one GPU hour, and scale to zero what is idle. Also measure the time from a wish of the user to a running result. Half the cost with three times the wait is no win.
4. **Easy to leave.** Use open interfaces and formats. A feature of one vendor stays behind a boundary that the platform owns. Write the way out before you adopt it.

They pull against each other. A managed service is easy to operate and hard to leave. Name the trade, and what you rejected.
