# Taste pack template

Copy this to `.shaztack/<task>/taste.md` and fill every field. A field with no
value means that the look is not decided yet. Decide it before you style.

The token file in the code holds the final values. If the user wants the voice and
art direction to outlive this task, offer to commit the pack as a doc.

```markdown
# taste: <pack name>

fits: <one line, who and what this look is for>
not for: <one line, where this look fails>

## palette

art: <3 to 5 hex values that the images use>

scheme <name> (light)
  page        #......  page background, same as the art background
  card        #......  cards and panels
  text        #......
  quiet-text  #......  captions, metadata, secondary text
  line        #......  borders and dividers
  accent      #......  buttons, links, the one place the eye lands
  on-accent   #......  text on the accent

scheme <name> (dark)
  <the same seven roles>

## type

display: <font>
body: <font>
fallback pair: <font> + <font>
source: <Google Fonts or Fontsource, free only>
scale ratio: <1.2 to 1.25 for UI, 1.333 or more for editorial>

## shape

radius: <one scale, for example 0 / 4 / 8, or 0 everywhere>
shadow: <none, or one scale with two or three steps>
borders: <hairline, heavy rule, none>
density: <airy, balanced, dense>

## motion

personality: <none, quiet fades, crisp, playful springs>
spring bounce: <0 to 0.25>

## voice

tone: <for example plain and direct, wry, formal>
words to use: <the audience's own nouns>
words to avoid: <generic phrases, for example "unlock", "seamless">

## art direction

technique: <medium, texture, line weight, lighting>
subjects: <objects that the audience handles every day>
slots:
  <slot name> -> <idea it draws> -> <wide | square | tall>

## do

- <rule>

## don't

- <rule>
```
