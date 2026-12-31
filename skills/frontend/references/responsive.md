# Responsive

Distilled from https://github.com/kylezantos/responsive-craft, read on
2026-11-30. This file restates its ideas in its own words.

Responsive work breaks at the in-between sizes, not at the named breakpoints.
An agent has no canvas, so it must write the behavior down before the CSS.

## Escalation model

Use the simplest layer that solves the problem, and stop there.

| Layer | Tool | Handles |
|---|---|---|
| Continuous | `clamp()`, fluid tokens, `cqi` units | font size, padding, gap |
| Intrinsic | `auto-fit`, `minmax()`, `flex-wrap`, `:has()` | wrapping without any query |
| Component | `@container` | a component that adapts to its container |
| Structural | `@media (min-width: ...)` | page-level shifts only: nav, column count, sidebar |

A card in a sidebar and a card in a full-width section use the same CSS. Write
media queries mobile-first with `min-width`, never desktop-first with `max-width`.

## Describe before you code

Before the CSS of each major component, write one behavior table in `design.md`,
or in your reply for a small change. Never put it in a code comment:

```
Component: ProductCard   Type: reflow
| Viewport   | Layout                  | Changes            |
| < 640px    | stacked                 | image full width   |
| 640-1023px | row, image left at 40%  | 2-line title       |
| 1024px+    | grid card, 320px        | image on top       |
```

Types: reflow, expand or contract, reveal or hide, transform (for example a nav
bar that becomes a menu button).

## Design forks

A fork is a desktop pattern with more than one valid mobile form. Never pick
silently. Present two or three options with the trade-off, and the user decides.

| Desktop pattern | Mobile options | Question that decides it |
|---|---|---|
| Sidebar with mixed content | drawer, tab bar, inline accordion | how often is it used, and how many sections? |
| Table with 6 or more columns | horizontal scroll with sticky first column, card per row, priority columns with expand | do users compare across rows or read one row? |
| Multi-panel dashboard | tabs, stacked with anchor nav, collapsed summaries | monitoring, workflow, or sequential? |
| Hero with video or complex art | simplified, separate mobile hero, headline and CTA only | is the CTA the whole point? |
| Several sticky bars | keep all, merge subnav into header, filters behind a button | which bars must stay visible? Over 15% of a phone screen is too much. |
| Deep navigation | menu with accordions, bottom tabs, search first | browse or search? 3 to 5 top sections fit tabs. |
| Long form | single column, steps, accordion sections | fill once or edit many times? |
| Bento grid | full-width stack, horizontal scroll groups, 2-column mini grid | does the featured card hierarchy matter? |

## Foundation

```html
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
```

```css
*, *::before, *::after { box-sizing: border-box; }
img, video, svg { max-width: 100%; height: auto; }
input, textarea, select { font-size: max(16px, 1rem); }
.content { max-width: min(1200px, 100% - 2rem); margin-inline: auto; }
```

Layout dimensions that change at breakpoints, for example `--header-height`,
are tokens.

## Failure patterns

Scan every responsive change for these before you report it.

1. `100vh` on a full-height section. Use `100svh` with a `100vh` fallback, and `dvh` only for chat inputs and modals.
2. Desktop-first `max-width` media queries.
3. A flex child with dynamic text and no `min-width: 0`. Long names and URLs overflow.
4. `overflow: hidden` on an ancestor of a sticky element. Use `overflow: clip`.
5. A sticky child of flex or grid without `align-self: start`. It stretches and never sticks.
6. `transform`, `filter`, `backdrop-filter`, or `will-change` on an ancestor of a `position: fixed` element. Fixed then follows the ancestor, not the viewport.
7. Input text under 16px. iOS Safari zooms. Never fix it with `maximum-scale=1`.
8. Fixed or sticky bars without `env(safe-area-inset-*)`, including left and right in landscape.
9. A fixed bottom input with no virtual keyboard handling. Track `visualViewport` height in a CSS variable.
10. Z-index above 10, or `9999`. Use a z-index scale and `isolation: isolate`.
11. Two copies of a component shown and hidden per breakpoint. Use one component that adapts.
12. Images without `width` and `height`, or `object-fit` missing in a fixed box.
13. No `max-width` on content. Lines pass 80 characters on wide screens.

## Widths to check

320, 360, 390, 768 portrait, 1024, 1440, 1920, and 2560. Also check 50px above
and below every breakpoint, browser zoom at 200%, a landscape phone, long
unbreakable strings, a missing image, and RTL when the product ships an RTL
language.

At each width: no horizontal scroll, no text overflow, media inside its box,
touch targets 44px, navigation usable, body text 16px or more, wrapping where
intended, nothing off-screen, overlays stacked correctly, sticky elements not
overlapping each other.

A container query responds to the parent, not the viewport. Test it by setting
the parent width in the test, then assert the computed style.
