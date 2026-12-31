---
name: frontend
description: Builds, restyles and fixes user interfaces that look deliberate and hold up on every screen size, with a check in a real browser. Use for a landing page, site, dashboard, screen or component, for "make it responsive", "fix the mobile layout", "make it look good" or "no slop". Not for a text-only change or for frontend logic without a visible effect.
---

# Frontend

An interface looks generic when nobody chose anything. Choose the content and the look first, then write the code. Read a reference only when its part starts.

## 1. Pick the way

| Work | Way |
|---|---|
| Layout or style of a screen that exists: a restyle, a responsive fix, one component without new behavior | This skill alone: Detect, Build, Check, Review. Without `flow.py`, because a picture proves it and an invented unit test does not. Commit only if the user asks |
| A new page, site or main screen, or any new behavior | `go`, as a feature. Each step of it uses its part from below |

| Step of `go` | Part from here |
|---|---|
| Give it a shape | Detect, Content, Look |
| Build and prove | Build, and Check for the slice |
| Break it on purpose | Faults in the behavior, such as a lost error state. Add the overflow sweep and axe as tests if the project has a browser test runner |
| Clean and review | Check, Review |

## 2. Detect

1. Read `package.json`, the lockfile, `components.json` and the global CSS file. Never assume a stack.
2. If the project has a design system, theme or component library, use it and take the look from it. Never add a second look, and skip choosing a new one.
3. If there is no stack and the user named none, propose plain HTML and CSS for one static page. Otherwise propose Vite, React, TypeScript, Tailwind v4 and shadcn/ui. Both go through the checks for [libraries](../go/playbooks/libraries.md).
4. For a responsive fix, first take pictures as in part 6, at 320, 390, 768 and 1024px, as the state before. Change only the layout.

## 3. Content

Follow [content](references/content.md). Draft it from what already exists, then let the user correct it. Write it to `content.md` in the folder of the task. Do not pick a look before you can say in two sentences what the product is, who visits, and what they do next.

## 4. Look

1. Write down the purpose, the audience, one clear tone, and the one thing that a visitor will remember.
2. Fill in the [taste pack](references/taste-pack.md) as `taste.md` in the folder of the task. Choose by audience and subject first, by color second.
3. Check it against the slop tells in [craft](references/craft.md). A blue or violet primary color, or Inter as the body font, needs a written reason. Never reuse the look of an unrelated project.
4. Add `## Look` to `design.md`: colors with their roles, font pair, shape, motion, pictures, and why it fits. `flow.py` then shows it on the page that the user approves, so the yes counts for the look too.
5. List each desktop pattern that has more than one good mobile form, from [responsive](references/responsive.md), with your recommendation. The user decides these.
6. For a new page, the first slice is the tokens and the page structure, picked by the user from three variants.

## 5. Build

A worker gets the paths of `taste.md`, `content.md` and the references of its slice in its brief.

1. **Tokens:** colors, type, spacing, radius, shadow, layers and motion stand in one token file, as in [stack](references/stack.md). No component holds a raw color, size or duration.
2. **Variants:** only for the first slice of a new page, as in [prototype](references/prototype.md). A worker cannot ask the user. It commits the variants only in its own worktree, you show them and stop until the user picks. Then a new worker builds the winner from the feature branch. The variants never reach that branch.
3. **Plain first:** structure, real copy and behavior before style. Include the empty, loading, error and partial states. Choose interactive parts from [components](references/components.md), native first.
4. **Responsive:** mobile first, with [responsive](references/responsive.md). It works at 320px and with the keyboard alone.
5. **Style:** apply the look with [craft](references/craft.md). Keep the accent for the one primary action, and build hierarchy with weight and color before size.
6. **Motion and icons:** follow [motion and icons](references/motion-icons.md). Start with no motion. Use one icon set.

Never invent testimonials, customers or numbers. Mark a missing picture with a named placeholder, and tell the user.

## 6. Check

Never say that an interface works before you saw it. Do not search the machine for a browser app. Try these in order, each as its own command, and use the first that works:

1. The browser tool that you already have
2. `agent-browser open <url>`
3. `npx --no-install playwright screenshot --viewport-size=390,844 <url> <file>`

`<url>` can be a `file://` path for a static page. The rest of the commands are in [verify](references/verify.md). Then:

1. Take pictures at 390, 768 and 1440px, in each color scheme of the project, and of each empty, loading and error state that changed. Save them in a temporary folder outside the repo, with full paths, because `agent-browser` puts a relative path in the folder where it first started.
2. Look at each picture and repair what you see, three rounds at most.
3. Run the overflow sweep, axe and the keyboard pass. Repair every serious or critical violation.
4. Search the changed components for raw values, with the command in [stack](references/stack.md).

If none of the three works, say so and list these as not proven. Ask before you install a tool or add a dependency.

## 7. Review

You chose the look, so your own approval does not count. Give a new agent that only reads the pictures, the diff, `taste.md` if there is one, and the references craft and stack. If you cannot start one, score it yourself and say so.

It gives the score from craft with one line of evidence for each item, and each code smell with file and line. For a small change, only the items that it touches. In `go`, each one becomes a `Finding:` in `review.md`.

Repair the confirmed findings once, take new pictures and score again. The goal is 26 of 32, with no 0 on slop, contrast or focus. If it is still lower, report what is left and stop.

## Report

Show the user the pictures from before and after, because they judge the look. Name the check with its result, the score, every defect that is still visible, and what is not proven.
