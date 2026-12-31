# Prototype variants

Adapted from the UI prototype method in https://github.com/mattpocock/skills
(skills/engineering/prototype/UI.md).

Use this in the first slice of a new page or main screen. Skip it for a single
component or a restyle that keeps the layout.

## Make three variants

1. Build three variants of the page on one route, switched by `?variant=A`, `B`, or `C`.
2. If a host page exists, render the variants inside it with its real header, data, and density. A page in a vacuum hides design problems.
3. Every variant uses the same tokens and the same real copy from `content.md`.
4. Variants differ in structure: layout, information order, and the primary affordance. Variants that differ only in color or copy are not variants.
5. If two variants come out alike, redo one with an explicit ban, for example "no card grid".
6. Variants are read-only. Point any mutation at a stub.

## Switcher

Add one fixed pill at the bottom center:

- Left and right arrows cycle the variants and wrap around. The arrow keys do the same, except while an input, textarea, or contenteditable element has focus.
- A label shows the variant key and its name, for example `B (sidebar layout)`.
- The switcher updates the URL search parameter, so a variant is shareable and survives reload.
- The switcher renders only when `process.env.NODE_ENV !== 'production'` or the equivalent check.

## Pick and clean up

1. Give the user the URL and the variant keys. Take screenshots of each variant at 1440 and 390px. Then stop and wait for the choice. The variants stay in their worktree.
2. The user picks a variant, or combines parts, for example "the header from B with the sidebar from C".
3. Record the choice and the reason in `design.md`, under `## Changes in the build`.
4. Build the winner properly from the feature branch. The switcher and the other variants never get there.
