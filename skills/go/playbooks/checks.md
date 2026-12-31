# Checks

A new project gets one check command in its first slice, such as `make check`, and CI that runs it. It covers format, lint, a limit on complex functions, and tests. A second command, such as `make test`, runs only the tests. Both work in a clean copy. Pin the tools in the project, so that a fresh clone can run it.

| Project | Format and lint | Limit on complex functions |
|---|---|---|
| Go | `golangci-lint` | `gocognit` |
| Python | `ruff format --check` and `ruff check`, with `A005` and `strict-checking = true` under `lint.flake8-builtins`, so that no file takes the name of a standard module | `C901` at 10, in `ruff.toml`. Never a `pyproject.toml` without a `[project]` table |
| TypeScript | `prettier --check`, `eslint` | the `complexity` rule of `eslint` |
| Terraform | `terraform fmt -check`, `terraform validate`, `tflint` | |
| Kubernetes manifests | `kubeconform` | |

In an existing project, propose what is missing and do not add it.

When a function is over the limit, split it by responsibility. Never split it only to lower the score: a helper that decides nothing makes the code harder to read. Never raise the limit to pass.
