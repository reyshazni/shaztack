# The text of a pull request

If the repo has its own template, use that one: `.github/pull_request_template.md` or `.gitlab/merge_request_templates/`. Otherwise use this one.

## Template

```markdown
<prefix>(<scope>): <5 words at most>

## Why

- <The problem before this change, and who has it.>

## What

- <What is different now. Start with a verb. Name the file where the review starts.>

## Impact

- <What a caller, user or operator notices, or "No change for callers". New settings, migrations, API changes.>

## Risk and mitigation

- <A real risk of this diff, and what prevents it or how to undo it.>
- <What was proven, with the run.>
- <What is not proven.>
```

## Fill it

- Stay under 30 lines. Write 1 to 3 bullets for each heading, with one idea in each bullet.
- Start the title with `feat`, `fix`, `chore`, `ci` or `docs`, then the [scope](#the-scope) in round brackets. Never use square brackets.
- Use only facts from the diff, the notes or the user. Write "tested" only if there is a run. If nothing gives the reason for the change, ask the user.
- Never leave out what is not proven. If there is nothing, write "Nothing known".
- Leave out paths of your machine, plan names, `.shaztack` and any line about the tool that wrote the text.
- Stop after the last bullet.

## The scope

The scope says what the change is about, in the word that the people of this repo use. Look at what the repo holds, and take the first row that fits:

| The repo holds | Scope | Example |
|---|---|---|
| Kubernetes manifests or infrastructure code, and the change is for one cluster or environment | The name of the cluster or environment | `feat(prod-east-1): add a node pool` |
| The same, and the change is for one component, also in many clusters | The component | `feat(ingress): raise the body limit` |
| A product or service, and there is a ticket | The ticket | `fix(SHOP-12): keep cart after login` |
| A product or service without a ticket | The part that changes | `feat(search): filter by price` |

Take the name from the folder, module or ticket. Do not invent one. If the change has no single scope, leave out the brackets: `chore: update dependencies`. If a CI check refuses this format, follow the check.

## Example

```markdown
fix(SHOP-12): keep cart after login

## Why

- Customers who fill a cart and then log in find it empty.

## What

- Merge the guest cart into the cart of the account at login. Start the review in `cart/merge.py`.
- Keep the higher quantity when both carts hold the same item.

## Impact

- Customers see their guest items after login.
- No new settings, no migration and no API change.

## Risk and mitigation

- A failed merge could block the login. The login goes on, and the guest cart stays for the next try. To undo the change, revert it.
- `make check` passes, with a test for each of the three merge cases.
- Not proven: two logins of one customer at the same moment.
```
