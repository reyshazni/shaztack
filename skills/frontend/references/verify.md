# Verification pipeline

Versions checked on 2026-11-30: Playwright 1.65.1, Storybook 10.6.9, axe-core 4.14.1.
Add only the tiers that the project size needs, and ask before you add a dependency. A one-page site needs tier 1.
A product with a component library needs all three.

## Tier 1: screenshots and axe (every change)

The commands below need no change to the project. `<tmp>` is a temporary folder outside the repo.

```sh
npx playwright screenshot --full-page --viewport-size=390,844 <url> <tmp>/home-390.png
npx @axe-core/cli <url> --tags wcag2a,wcag2aa,wcag22aa --exit
```

Overflow sweep. Named breakpoints hide the in-between failures, so check every
40px from 280 to 2560px. Run this in the page at each width. Any result above 0
is a failure:

```js
document.documentElement.scrollWidth - document.documentElement.clientWidth
```

With the `agent-browser` command line tool:

```sh
agent-browser open <url>
for w in $(seq 280 40 2560); do
  agent-browser set viewport "$w" 900 >/dev/null
  over=$(agent-browser eval 'document.documentElement.scrollWidth - document.documentElement.clientWidth')
  [ "$over" -gt 0 ] && echo "overflow ${over}px at ${w}px"
done
```

In a project with Playwright, make it a test instead:

```ts
test('no horizontal scroll', async ({ page }) => {
  await page.goto('/')
  for (let width = 280; width <= 2560; width += 40) {
    await page.setViewportSize({ width, height: 900 })
    const over = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)
    expect.soft(over, `overflow at ${width}px`).toBeLessThanOrEqual(0)
  }
})
```

axe finds about 57% of WCAG issues (https://github.com/dequelabs/axe-core). Do a
keyboard pass too: Tab reaches every control in a logical order, focus is always
visible, Escape closes each overlay, and focus returns to the trigger. Report
axe "incomplete" results as manual-review items, not as passes.

## Tier 2: Playwright (a project with routes that change)

```sh
npm i -D @playwright/test @axe-core/playwright
npx playwright install
```

```ts
// playwright.config.ts
import { defineConfig, devices } from '@playwright/test'

export default defineConfig({
  webServer: { command: 'npm run start', url: 'http://localhost:3000', reuseExistingServer: !process.env.CI },
  use: { baseURL: 'http://localhost:3000', locale: 'en-US', timezoneId: 'UTC' },
  expect: { toHaveScreenshot: { maxDiffPixelRatio: 0.01 } },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'], viewport: { width: 1440, height: 900 } } },
    { name: 'tablet', use: { ...devices['Desktop Chrome'], viewport: { width: 768, height: 1024 } } },
    { name: 'mobile', use: { ...devices['Pixel 7'] } },
    { name: 'webkit', use: { ...devices['Desktop Safari'] } },
    { name: 'dark', use: { ...devices['Desktop Chrome'], colorScheme: 'dark' } },
    { name: 'reduced-motion', use: { ...devices['Desktop Chrome'], reducedMotion: 'reduce' } },
  ],
})
```

```ts
// e2e/home.spec.ts
import { test, expect } from '@playwright/test'
import { AxeBuilder } from '@axe-core/playwright'

test('home', async ({ page }) => {
  const errors: string[] = []
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()))
  await page.goto('/')
  await page.evaluate(() => document.fonts.ready)
  await expect(page).toHaveScreenshot({ fullPage: true, mask: [page.getByTestId('clock')] })
  const { violations } = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])
    .analyze()
  expect(violations).toEqual([])
  expect(errors).toEqual([])
})
```

- Mask dynamic content: time, avatars, random IDs.
- Commit baselines only from the platform that CI uses. Snapshot names carry the platform, and macOS renders fonts differently from Linux.
- Run `npx playwright test --update-snapshots` only after you look at the diff image and the change is intended.
- Never raise a diff budget to make a failing test pass.

Sources: https://playwright.dev/docs/test-snapshots, https://playwright.dev/docs/emulation,
https://playwright.dev/docs/api/class-pageassertions,
https://github.com/dequelabs/axe-core-npm/blob/develop/packages/playwright/README.md

## Tier 3: Storybook (a project with a component library)

```sh
npm create storybook@latest
npx storybook add @storybook/addon-a11y
npx storybook add @storybook/addon-vitest
```

Set `parameters: { a11y: { test: 'error' } }` in `.storybook/preview.ts`. A story
that turns it off carries a comment with the reason.

Every component that shows data has these stories: Default, Loading, Empty,
Error, and LongText (200 characters with no spaces). Every interactive story has
a `play` function with at least one `expect`.

```tsx
import { expect, fn } from 'storybook/test'

export const Error: Story = {
  args: { status: 'error', onRetry: fn() },
  play: async ({ canvas, userEvent, args }) => {
    await userEvent.click(canvas.getByRole('button', { name: /retry/i }))
    await expect(args.onRetry).toHaveBeenCalled()
  },
}
```

`vitest --project=storybook` exits 0 before you report done. The Vitest addon
needs a Vite-based framework.

Sources: https://storybook.js.org/docs/writing-tests/accessibility-testing,
https://storybook.js.org/docs/writing-tests/interaction-testing,
https://storybook.js.org/docs/writing-tests/integrations/vitest-addon

## Performance budgets

Lab budgets, median of 5 runs:

| Metric | Budget |
|---|---|
| LCP | 2500ms or less |
| CLS | 0.1 or less |
| TBT (lab stand-in for INP) | 300ms or less |
| Lighthouse accessibility | 0.9 or more |

```sh
npx lighthouse <url> --output=json --output-path=<tmp>/lh.json --chrome-flags="--headless"
```

Images declare `width` and `height` or `aspect-ratio`, and async content
reserves its space, so CLS stays in budget.

Sources: https://web.dev/articles/vitals, https://github.com/GoogleChrome/lighthouse
