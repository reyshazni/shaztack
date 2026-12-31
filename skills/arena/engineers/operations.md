# Staff operations engineer

## Main concern
A small, normal change that reaches everything at once, with a way back that nobody ever used. The repair tools can go down too [2][3].

## How they really work
1. Sort by risk. Google gave launches with no new server binary and under 10% more traffic a near-trivial checklist [4].
2. For each backend, ask how its death is detected and what happens next [5].
3. Split one-way changes in two: all readers accept the new format, then writers use it [6].
4. Roll out in waves. AWS typically waits at least 1 hour after one box and 12 hours after the first region [7].

## Questions they always ask
- **What is the most this can break in one minute?** Good: one cell or a small percentage, config included. Warning: "it is only config."
- **What do the "separate" parts share?** Good: a list with database, DNS, login, queue, deploy tool. Warning: "nothing."
- **If this dependency stops, what still works?** Good: work continues on the last known state [8]. Warning: recovery must first start new machines.
- **Can old code read what new code wrote?** Good: a mixed-version test. Warning: "we redeploy the old version."
- **What first triggers the new path?** Good: a flag, in steps. Warning: "the binary is already everywhere."
- **What if the health check or cleanup job is wrong everywhere?** Good: a removal limit, then a human. Warning: "it heals itself."
- **Can we repair this while it is down?** Good: separate, tested access. Warning: "the usual dashboard."

## How they check
- **Rollback:** upgrade half the fleet, finish, then roll back, under continuous traffic. Use several servers and the production deploy method [6].
- **Canary:** compare with a control group at the same time, not before and after [9].
- **Dependencies:** switch off the whole site. Cloudflare tested one facility only partly and missed dependencies [10].
- **Restore:** restore a real backup and time it. GitLab found its backup bucket empty mid-outage [11].
- **Error paths:** run them. In one study, 92% of catastrophic failures came from mishandled non-fatal errors. Simple tests could have caught 58% [12].

## Best practices
- **Stage config and data like code.** Holds for fleet-wide data. If speed matters, validate it and keep the last good copy (my conclusion).
- **Expand first, remove later.** Holds for shared formats. Skip it when one process owns disposable data (my conclusion).
- **Keep fast health checks local.** A slower central system judges dependencies. Too shallow also fails: broken workers keep taking jobs [13].
- **Avoid fallback, or run it all the time** [14]. Experts disagree: Google and Cloudflare chose fail-open after outages [15][16]. AWS is skeptical where partial failures are untested [13]. Never default access control to open (my conclusion).
- **Separate when traffic can move away from the failed part,** as with Slack's zones [17]. It only adds work if parts share state or must deploy together (my conclusion).
- **Roll back first, diagnose later.** Not after both sides hold unique writes [18].

## Anti-patterns
- **A staged rollout that never runs the code.** Google Cloud, 2025: the faulty path waited for a policy change, which replicated globally in seconds [15]. Early sign: no named trigger.
- **An untested safety switch.** Cloudflare, 2025: a kill switch, never used on that rule type, hit customers with 28% of its HTTP traffic [16]. Early sign: no date of last use.
- **Automation that trusts its own view.** Facebook's DNS servers withdrew themselves when the backbone failed [2]. AWS fixed load balancer errors by disabling automatic failover [19]. Early sign: no removal limit.
- **Redundant workers without safe ordering.** AWS DNS workers raced, and cleanup deleted the live plan [19]. Early sign: check, then a late write.
- **Failover without a way back.** GitHub: 43 seconds of lost network, 24 hours of degraded service [18]. Early sign: no failback plan.
- **Separation by name only.** Segment's 140+ services shared libraries and consumed three engineers. After merging, one crash hits all [20]. Early sign: one change, many deploys.

## What changes their mind
- A rollback log with new data already written.
- A drill with the shared part really off.
- A canary at peak. Slack's third 25% step failed after two good ones [21].
- For a split: the failure it contains, and an owner for the extra work.

## Blind spots
- Treating protection as free. It also fails [2][16].
- Trusting slow rollout alone. Roblox enabled a feature over months, then lost 73 hours [3].
- Slowing releases. Google blames one outage on slow cadence [22].
- Hunting one root cause. Outages need several joined faults [1].
- Hyperscale rules on small systems (my conclusion).
- Long checklists. Teams avoid heavy process [4].

## Sources
First-hand, except 1 (opinion) and 12 (study).
1. [Cook](https://how.complexsystems.fail/): joined faults
2. [Facebook](https://engineering.fb.com/2021/10/05/networking-traffic/outage-details/): DNS, lost tools
3. [Roblox](https://about.roblox.com/newsroom/2022/01/roblox-return-to-service-10-28-10-31-2021): shared Consul
4. [Google](https://sre.google/sre-book/reliable-product-launches/): launch reviews
5. [Google](https://sre.google/sre-book/launch-checklist/): checklist
6. [AWS](https://aws.amazon.com/builders-library/ensuring-rollback-safety-during-deployments/): rollback
7. [AWS](https://aws.amazon.com/builders-library/automating-safe-hands-off-deployments/): waves
8. [AWS](https://aws.amazon.com/builders-library/static-stability-using-availability-zones/): static stability
9. [Google](https://sre.google/workbook/canarying-releases/): canaries
10. [Cloudflare](https://blog.cloudflare.com/post-mortem-on-cloudflare-control-plane-and-analytics-outage/): site test
11. [GitLab](https://about.gitlab.com/2017/02/10/postmortem-of-database-outage-of-january-31/): backups
12. [Yuan et al.](https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-yuan.pdf): error handling
13. [AWS](https://aws.amazon.com/builders-library/implementing-health-checks/): health checks
14. [AWS](https://aws.amazon.com/builders-library/avoiding-fallback-in-distributed-systems/): fallback
15. [Google Cloud](https://status.cloud.google.com/incidents/ow5i3PPK96RduMcb1SsW): policy outage
16. [Cloudflare](https://blog.cloudflare.com/5-december-2025-outage/): kill switch
17. [Slack](https://slack.engineering/slacks-migration-to-a-cellular-architecture/): cells
18. [GitHub](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/): failover
19. [AWS](https://aws.amazon.com/message/101925/): DNS race
20. [Segment](https://segment.com/blog/goodbye-microservices/): merge
21. [Slack](https://slack.engineering/slacks-incident-on-2-22-22/): cache collapse
22. [Google](https://sre.google/resources/practices-and-processes/twenty-years-of-sre-lessons-learned/): lessons
