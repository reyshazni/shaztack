# Motion and icons

Versions checked on 2026-11-30: motion 14.14.0, lucide-react 1.84.0.

## When to animate

Animate only to explain cause and effect, or for one rare moment of delight.
Motion is never the only signal for a state change.

- A component that a user meets many times a day gets no animation, or a fade of 150ms or less.
- An action started from the keyboard or a command palette never animates.
- Animate one or two elements per view at most.
- No infinite animation in the viewport, except a muted loop that carries no information.

Sources: https://emilkowal.ski/ui/you-dont-need-animations,
https://developer.apple.com/design/human-interface-guidelines/motion,
https://vercel.com/design/guidelines

## Numbers

| Element | Duration | Easing |
|---|---|---|
| Tooltip, dropdown, popover | 150 to 200ms | ease-out |
| Dialog, sheet, page section | 200 to 300ms | `cubic-bezier(0.2, 0, 0, 1)` |
| Exit of any element | about 75% of its enter | ease-in or the same curve |
| Spinner, progress | continuous | linear |

- UI animation stays at 300ms or less.
- Never scale from 0. Start at 0.93 or higher. A press scale is 0.97.
- Set `transform-origin` to the trigger for popovers and menus.
- In product UI, a spring has `bounce` 0.25 or less. Use `bounce: 0` when the brand is not playful.
- When one tooltip is open, the next tooltip opens with no delay and no animation.
- Every animation can be interrupted.

Sources: https://emilkowal.ski/ui/7-practical-animation-tips,
https://github.com/material-foundation/material-tokens/blob/json/css/motion.css,
https://motion.dev/docs/react-transitions

## Performance

- Animate `transform` and `opacity` only. Never animate `width`, `height`, `top`, `left`, or a CSS variable.
- Never write `transition: all`. Name each property.
- Use `will-change` only on an element that animates right now.
- Use `filter: drop-shadow()` over an animated `box-shadow`, and `clip-path: inset()` over an animated `border-radius`.

Source: https://motion.dev/docs/performance

## CSS first

Hover, focus, press, and simple enter transitions are CSS. Use the View
Transitions API for page and state changes when the target browsers support it.
Add the Motion library only for layout animation, shared elements, exit
animation, gestures, or springs.

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
```

## Motion library (React)

- Import from `motion/react` (vanilla: `motion`). Never import `framer-motion` in new code.
- Wrap the app in `<MotionConfig reducedMotion="user">`. Check `useReducedMotion()` for parallax, autoplay, and large movement, and swap movement for a fade.
- Keep the condition inside `<AnimatePresence>`, and give each child a stable `key`. If `AnimatePresence` itself unmounts, exits do not run.
- Make layout changes through `style` or `className`, then add `layout`. Add `layout` to children that distort. Set `borderRadius` and `boxShadow` through `style`.
- When more than three components animate, use `m` from `motion/react-m` in `<LazyMotion features={domAnimation}>`. Use `domMax` only for drag or layout.

Sources: https://motion.dev/docs/react, https://motion.dev/docs/react-animate-presence,
https://motion.dev/docs/react-layout-animations, https://motion.dev/docs/react-accessibility,
https://motion.dev/docs/react-reduce-bundle-size

## Magic UI

Magic UI installs through the shadcn registry: `npx shadcn@latest add @magicui/<name>`.
Most of its effects are the signature of a generated landing page.

- Never use: meteors, particles, sparkles text, aurora text, rainbow button, shimmer button, border beam, shine border, neon gradient card, retro grid, warp background, light rays, confetti, smooth cursor, hyper text, morphing text, word rotate, orbiting circles, icon cloud, globe.
- Allowed, one per page, with a clear job: blur fade (subtle enter), number ticker (a real metric), marquee (customer logos), dot or grid pattern, noise texture, progressive blur, file tree, terminal, device mockups.

Source: https://magicui.design/docs/installation. The lists are a judgment call.

## Icons (Lucide)

- One icon set per product. Never mix sets. Never use an emoji as an icon.
- One stroke width everywhere: 2 by default, or 1.5 when set globally.
- Icon size matches the text: a 16px icon next to 14 to 16px text. Size with `1em` when the icon sits inline.
- Import named icons: `import { Camera } from "lucide-react"`.
- Decorative icons keep the default `aria-hidden`. An icon-only button carries its name on the button, as visually hidden text or `aria-label`.
- An icon never carries meaning or state alone. Add text or a second cue.
- Use a custom glyph or an illustration where no stock icon is a clear symbol, and for empty states and hero areas. A stock icon in a hero reads as a placeholder.

Sources: https://github.com/lucide-icons/lucide/blob/main/docs/guide/react/getting-started.md,
https://github.com/lucide-icons/lucide/blob/main/docs/how-to/accessibility.md
