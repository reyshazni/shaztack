# Craft: slop tells, design rules, review score

Researched on 2026-11-30. A rule marked "convention" has no single primary
source. It is common practice among the sources below.

## Slop tells

A slop tell is a default that shows that nobody chose it. Count the tells on
each page. A page with 0 or 1 is clean. A page with 2 or more is not done.

Sources: https://cdn.jsdelivr.net/npm/pixelslop@0.3.8/dist/skill/resources/ai-slop-patterns.md,
https://www.925studios.co/blog/ai-slop-design-tells,
https://world.hey.com/kostac/spot-the-slop-a-ui-designer-s-guide-to-fixing-ai-defaults-4c448c9c

Visual:

1. A purple-to-blue or indigo gradient. The root cause is the Tailwind `indigo-500` default.
2. Gradient text on a headline.
3. Glassmorphism (blur on a translucent panel) used as decoration.
4. A near-black page with neon or cyan glow accents.
5. A pure `#000` or `#fff` background instead of a tinted one.
6. One radius and one soft shadow on everything.
7. Inter, Roboto, or `system-ui` for every text role.
8. Monospace on text that is not code, for a "tech" mood.
9. Thin generic line icons that fit any product.
10. Gray text on a colored background.
11. A thick colored border on one side of a card.
12. A decorative sparkline that carries no data.

Layout:

13. Three identical feature cards in a row: icon, title, two lines.
14. An icon above the heading in three or more sections.
15. More than 70% of text center-aligned.
16. The generic hero: heading, subtitle, two buttons, nothing specific.
17. A metric strip of huge numbers with small labels under them.
18. Cards inside cards.
19. The same padding on every section, with no rhythm.
20. Every button styled as primary.

Copy:

21. A headline with no weight: "Unlock the power of", "Build faster. Ship smarter.", "Elevate your workflow".
22. A subheading that repeats the heading.
23. Emoji bullets or checkmark lists.
24. Invented proof: stock avatars, "Sarah J., CEO", round numbers such as "10x" or "99.9%".

Code and motion:

25. Bounce or elastic easing.
26. The same hover zoom on every image.
27. `transition: all`, or motion on an action that happens many times a day.
28. Straight quotes, three dots instead of the ellipsis character, proportional digits in a table.

All fixes have one root. Fix the constraints before generation: the font pair,
the palette, the layout rules, and the voice. That is the taste pack.

## Type

- Use one fluid type scale. Each step is a `clamp()` value, so no breakpoint changes font size. Generate it at https://utopia.fyi/type/calculator/.
- Ratio 1.2 to 1.25 for product UI and dense pages. Ratio 1.333 or more only for an editorial display page.
- Body text is 16px or larger. Mobile inputs are 16px or larger, or iOS zooms in.
- Body measure is 45 to 75 characters. Set `max-inline-size: 60ch` on text blocks (https://every-layout.dev/rudiments/axioms/).
- Body line height is about 1.5. Display text at 48px or larger has a line height of 1.0 to 1.15 and tracking of -0.01 to -0.03em (convention).
- All caps text has 0.05 to 0.12em letter spacing (convention).
- Headings use `text-wrap: balance`. Body text uses `text-wrap: pretty` (https://developer.mozilla.org/en-US/docs/Web/CSS/text-wrap).
- Use two weights: 400 to 500 for body, 600 to 700 for emphasis. Never use a weight under 400 in UI.

## Hierarchy and spacing

Sources: https://medium.com/refactoring-ui/7-practical-tips-for-cheating-at-design-40c736799886

- Build hierarchy with weight and color first, and size last.
- Use three text tones: primary, secondary, and tertiary. De-emphasize with color, not with a lighter weight.
- Use one spacing scale on a 4px base: 4, 8, 12, 16, 24, 32, 48, 64, 96. A value outside the scale needs a reason.
- Vary the rhythm. Space between sections is larger than space inside them.
- Give each screen exactly one primary action. Other buttons are secondary or tertiary.
- A nested radius is never larger than its parent radius. Inner radius = outer radius minus the padding (convention).
- Use one shadow scale and one z-index scale, both as tokens.

## Color

Sources: https://evilmartians.com/chronicles/oklch-in-css-why-quit-rgb-hsl,
https://git.apcacontrast.com/documentation/APCA_in_a_Nutshell.html

- Write color tokens in OKLCH. Make shades by changing L, with hue and chroma fixed.
- Tint neutrals toward the brand hue with a chroma of about 0.005 to 0.02.
- Use one accent hue. Split surfaces as about 60% neutral, 30% secondary, 10% accent (convention).
- Never use pure `#000` or `#fff` as a page background.
- If the primary color is a blue 500 to 600, an indigo, or a violet, or the body font is Inter, Roboto, or Poppins, write the reason in the look or change it.

Contrast:

| Content | WCAG 2.2 AA | APCA target |
|---|---|---|
| Body text | 4.5:1 | Lc 75 or more, Lc 90 preferred |
| Large text, headlines | 3:1 | Lc 45 or more |
| UI controls, icons, focus ring | 3:1 | Lc 60 for labels |
| Placeholder, disabled | none | Lc 30 |

WCAG AA is the floor. APCA tunes the design. Hover, active, and focus states
have more contrast than the rest state. Measure light and dark schemes
separately.

## Dark mode

Source: https://github.com/vercel-labs/web-interface-guidelines

- Set `color-scheme: dark` on `html`, so scrollbars and form controls follow.
- Never invert the light palette. Design the dark scheme with the same roles.
- Show elevation with lighter surfaces, not with shadows. Lower the accent chroma (convention).

## Interaction details

Source: https://github.com/vercel-labs/web-interface-guidelines

- Hit targets are 24x24 CSS px or larger on desktop (WCAG 2.5.8), and 44px or larger on touch.
- Every interactive element has hover, `:focus-visible`, active, and disabled states. A press state never shifts layout.
- Focus rings are always visible and never clipped.
- Show a loading indicator only after 150 to 300ms, and keep it for at least 300 to 500ms. Keep the label next to the spinner.
- Use `overscroll-behavior: contain` in modals and drawers.
- Keep the scroll position on Back and Forward.
- Use `font-variant-numeric: tabular-nums` for numbers in columns, prices, and timers.
- Use curly quotes, the ellipsis character, and a non-breaking space between a number and its unit (`10&nbsp;MB`).
- Use `min-h-dvh`, not `100vh`. Never disable zoom. No horizontal scroll at any width.
- Forms: visible labels, errors under the field with `aria-describedby`, never block paste, keep submit enabled except while a request is in flight.

## States, copy, and images

- Every data view has empty, loading, error, and partial states. A loading skeleton matches the final layout. An error says what happened and what to do next.
- Copy is specific to this product: named nouns, real numbers, the reader's words. Never use lorem ipsum or invented testimonials.
- Use one image direction from the taste pack (photo, illustration, or diagram) on every screen. No stock 3D blobs.
- Images declare `width` and `height` or `aspect-ratio`.

## Review score

A fresh reviewer scores each item 0, 1, or 2. Ship at 26 or more out of 32,
with no 0 on items 1, 9, or 10.

1. Slop tells: 1 or fewer per page.
2. The font pair matches the taste pack. No role falls back to Inter or `system-ui` by accident.
3. One fluid type scale, ratio 1.2 to 1.25 (editorial 1.333), no off-scale sizes.
4. Measure 45 to 75ch, body line height about 1.5, display line height about 1.1 with tight tracking.
5. Caps tracked, headings balanced, body text pretty.
6. Hierarchy by weight and color first, two weights, nothing under 400.
7. Spacing on the 4px scale, with rhythm between sections.
8. Radius and shadow from tokens, nested radius no larger than its parent.
9. Contrast passes WCAG AA in both schemes, body text APCA Lc 75 or more.
10. Focus visible, hit targets 24px desktop and 44px touch.
11. OKLCH tokens, tinted neutrals, one accent, no pure black or white.
12. Dark mode designed, not inverted, `color-scheme` set.
13. Copy specific: no generic hero phrases, no invented proof, no emoji bullets.
14. Empty, loading, and error states exist and follow the loader timing.
15. Motion under 300ms, transform and opacity only, reduced motion handled.
16. Details: tabular digits, curly quotes, ellipsis character, non-breaking units, overscroll contained, images follow the pack.
