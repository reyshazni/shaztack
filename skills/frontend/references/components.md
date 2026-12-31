# Interaction components: native first

Versions checked on 2026-11-30. Before you add any library below, try the native
option in its row. Before you use a feature that MDN labels "newly available" or
"limited availability", check that the target browsers support it.

| Job | Native option | Library | Use the library when |
|---|---|---|---|
| Modal | `<dialog>` with `showModal()` | Radix Dialog through shadcn/ui | the project already uses Radix |
| Popover, menu, tooltip | `popover` attribute with CSS anchor positioning (Baseline 2026) | Floating UI | older browsers, virtual anchors, complex collision |
| Command palette | none | cmdk 1.1 | always |
| Toast | `role="status"` live region | Sonner 2.0 | stacking, promise states, swipe |
| Carousel | CSS scroll snap with prev and next buttons | Embla Carousel 8.6 | loop, autoplay, synced thumbnails, drag physics |
| Drag and reorder | HTML Drag and Drop API | `@dnd-kit/react` 0.5 | sorting, touch, keyboard |
| Chart | inline SVG or a `<table>` | Recharts 3.11 | interactive axes, tooltips, many series |

## Floating UI

```tsx
const { refs, floatingStyles, context } = useFloating({
  open, onOpenChange,
  middleware: [offset(8), flip(), shift()],
  whileElementsMounted: autoUpdate,
})
const { getReferenceProps, getFloatingProps } = useInteractions([
  useHover(context), useFocus(context), useDismiss(context), useRole(context),
])
```

- Always pass `whileElementsMounted: autoUpdate`, or the element does not follow scroll and resize.
- Use `@floating-ui/react-dom` for positioning only, and `@floating-ui/react` for interactions too.
- A disabled button fires no events. Never attach a tooltip to it. Use `aria-disabled` or wrap it.

Source: https://floating-ui.com/docs/react

## cmdk

- Give every `Command.Item` a unique `value`.
- Above about 2,000 items, set `shouldFilter={false}`, filter yourself, and virtualize.
- `Command.Dialog` wraps a Radix dialog. For SSR, render it with `open={false}`.

Source: https://github.com/dip/cmdk

## Sonner

- Mount one `<Toaster />` at the root. A second one needs an `id`.
- A toast never carries a critical error alone. Show the error next to its cause too.
- Set `closeButton` when a toast holds an action.

Sources: https://github.com/emilkowalski/sonner, https://sonner.emilkowal.ski/toaster

## Embla Carousel

- The carousel works with scroll snap alone. Prev and next buttons have labels.
- Embla v8 adds no ARIA. Add the region label, slide labels, and buttons yourself.
- Stay on v8 until v9 is final. v9 renames `scrollNext` to `goToNext`.

Source: https://github.com/davidjerleke/embla-carousel/discussions/1271

## dnd kit

- New code uses `@dnd-kit/react` with `DragDropProvider`, `useDraggable`, `useDroppable`, and `useSortable`. `@dnd-kit/core` is legacy and frozen.
- Every drag interaction has a keyboard path. Native drag and drop alone fails for a reorder list.
- In `onDragEnd`, return early when `event.canceled` is true.

Source: https://dndkit.com/react/quickstart

## Recharts

- Give the chart a sized parent, or `responsive` with an `aspectRatio`.
- Keep `accessibilityLayer` on (the v3 default).
- Pair every chart with a text summary or a data table. Color is never the only encoding.

Sources: https://recharts.github.io/en-US/guide/getting-started/,
https://github.com/recharts/recharts/wiki/3.0-migration-guide
