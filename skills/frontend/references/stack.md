# Stack: tokens, Tailwind v4, shadcn/ui, Radix

Versions checked on 2026-11-30: tailwindcss 4.3.5, shadcn CLI 4.23.1, radix-ui
1.8.1, class-variance-authority 0.7.1, prettier-plugin-tailwindcss 0.8.1. If the
project pins other majors, read the docs of the pinned version first.

## Detect before you build

Read `package.json`, the lockfile, `components.json`, and the global CSS file
before you write code. Never assume a stack. If the project already has a
component library or a design system, use it and skip the setup below.

## Token architecture

Use three tiers. One file holds all of them.

1. Primitive tokens are raw scales in `@theme`, for example `--color-ink-900: oklch(...)`. Reset the default palette with `--color-*: initial;` when the pack defines its own.
2. Semantic tokens are roles in `:root` and in the dark scheme: `--background`, `--foreground`, `--card`, `--primary`, `--primary-foreground`, `--muted`, `--border`, `--ring`, and the others. They reference primitives.
3. Component tokens are rare. Use one only when a value differs per component, for example `--sidebar-*`.

Map semantic tokens into utilities with `@theme inline`:

```css
@import "tailwindcss";

:root {
  --background: oklch(0.97 0.01 85);
  --foreground: oklch(0.29 0.06 255);
  --primary: oklch(0.47 0.17 25);
  --primary-foreground: oklch(1 0 0);
}
.dark {
  --background: oklch(0.2 0.02 255);
  --foreground: oklch(0.94 0.01 85);
}

@custom-variant dark (&:where(.dark, .dark *));

@theme inline {
  --color-background: var(--background);
  --color-foreground: var(--foreground);
  --color-primary: var(--primary);
  --color-primary-foreground: var(--primary-foreground);
}
```

Dark mode changes semantic values only. Components never use `dark:` for color.
If the theme has a manual toggle, add an inline script in `<head>` that sets the
class before first paint, so the page never flashes the wrong theme.

To add a color, add it in three places: `:root`, `.dark`, and `@theme inline`.

Sources: https://ui.shadcn.com/docs/theming, https://tailwindcss.com/docs/theme,
https://tailwindcss.com/docs/dark-mode

## Tailwind v4

- Configuration lives in CSS with `@theme`. A v4 project has no JS theme configuration.
- Never build class names from strings, for example `` `bg-${c}-500` ``. Tailwind does not detect them. Map a prop to a full class string.
- Use an arbitrary value only for a true one-off. A value that repeats becomes a token. A value that matches a theme step uses the step.
- Use `@container` for component layout and breakpoints for page layout.
- Use `@apply` only in `@layer base` or for one element where a component is too heavy.
- Use `!` (important) never, unless a third-party style leaves no other path.
- Use `size-4`, not `w-4 h-4`.

Sort classes with Prettier:

```json
{
  "plugins": ["prettier-plugin-tailwindcss"],
  "tailwindStylesheet": "./src/styles/globals.css",
  "tailwindFunctions": ["cn", "cva", "clsx"]
}
```

Sources: https://tailwindcss.com/docs/detecting-classes-in-source-files,
https://tailwindcss.com/docs/styling-with-utility-classes,
https://github.com/tailwindlabs/prettier-plugin-tailwindcss

## shadcn/ui

- Add components with `npx shadcn@latest add <name>`, or the runner of the project's package manager. Run `view <name>` or `--dry-run` first. Never hand-copy component code.
- Commit `components.json`. On v4, `tailwind.config` is `""`.
- `style`, `baseColor`, and `cssVariables` cannot change after init.
- Every class merge goes through `cn()`.
- Define variants with `cva` and set `defaultVariants`. Variants use semantic utilities only.
- Write components as plain functions typed with `React.ComponentProps<"button">`. New v4 code has no `forwardRef`. Each component sets `data-slot`.
- Use `tw-animate-css`, not `tailwindcss-animate`.
- To change a component, add or edit a variant in its one source file. Never fork a second copy.

Reference shape, from the shadcn v4 button:

```tsx
import { Slot } from "radix-ui"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "@/lib/utils"

const buttonVariants = cva("inline-flex items-center gap-2 rounded-md text-sm font-medium", {
  variants: {
    variant: { default: "bg-primary text-primary-foreground", ghost: "hover:bg-muted" },
    size: { default: "h-9 px-4", icon: "size-9" },
  },
  defaultVariants: { variant: "default", size: "default" },
})

function Button({ className, variant, size, asChild = false, ...props }:
  React.ComponentProps<"button"> & VariantProps<typeof buttonVariants> & { asChild?: boolean }) {
  const Comp = asChild ? Slot.Root : "button"
  return <Comp data-slot="button" className={cn(buttonVariants({ variant, size, className }))} {...props} />
}

export { Button, buttonVariants }
```

Sources: https://ui.shadcn.com/docs/cli, https://ui.shadcn.com/docs/components-json,
https://ui.shadcn.com/docs/tailwind-v4

## Radix primitives

- With `asChild`, the child spreads all props and accepts a ref. A non-interactive child stays your accessibility job.
- Every `Dialog`, `AlertDialog`, and `Sheet` has a `Title`. Hide it with `VisuallyHidden` when it must not show.
- Use controlled state (`open` with `onOpenChange`) or uncontrolled state (`defaultOpen`), never both. To close after an async submit, use controlled state.
- Style state with `data-[state=open]:` and `aria-*` variants, not with classes toggled from JS.
- Radix gives roles, keyboard support, and focus movement. You still give labels and descriptions.

Sources: https://www.radix-ui.com/primitives/docs/guides/composition,
https://www.radix-ui.com/primitives/docs/components/dialog,
https://www.radix-ui.com/primitives/docs/overview/accessibility

## Code smells to reject

- Raw palette or hex in a component: `bg-blue-600`, `bg-[#316ff6]`, `text-white` where a token exists.
- An arbitrary value that duplicates a theme step: `p-[16px]`, `rounded-[8px]`.
- A class string built with interpolation, or joined with a template string instead of `cn()`.
- Two conflicting utilities on one element.
- Copies of one component with drifted variants.
- A long `className` passed down through several layers. Use a variant or composition.
- A `div` with `onClick` used as a button.
- A dialog without a title, or a silenced accessibility warning.
- `z-[9999]` to fix portal layering. Use a z-index scale token.
- A `tailwind.config.js` theme in a v4 project.

Run this over the changed components. Any hit needs a token or a written reason.

```sh
grep -rnE '(bg|text|border|ring)-(red|blue|gray|slate|zinc|indigo|violet|purple)-[0-9]|#[0-9a-fA-F]{3,8}|\[[0-9]+px\]' <changed files>
```
