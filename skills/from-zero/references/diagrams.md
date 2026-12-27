# Diagrams

Draw when a picture explains better than a sentence: a flow, a layout, parts of a whole, before and after, change over time. A full section usually has 3 to 8. A short lesson has 1 to 3. No decoration: if removing the diagram loses nothing, remove it.

## Rules

1. Write the drawing directly in the section as one block, with **a blank line before and after and none inside**. A blank line inside ends the block, and the rest prints as raw code.
2. `viewBox="0 0 720 H"`. The width is always 720. Choose H to fit, at most about 620.
3. **Colours only as variables,** so that every theme can recolour them: `fill="var(--sand)"`. A fixed colour like `#b9541a` stays orange in the black-and-white theme.
4. Text 13 to 15, never under 12. Labels `font-weight="500"`, titles `font-weight="600"`. Do not set a font; the page supplies it.
5. Set `fill="var(--ink)"` on the root `<svg>`. Shapes that are only outlines need `fill="none"`, or they fill with ink.
6. Text must fit its box. At size 14, allow about 7.5 units per Latin character plus 12 of space on each side. Devanagari and Arabic need a little more, Chinese and Japanese about 15 per character.
7. Lines and arrows never cross words. Nothing goes outside the viewBox. Keep 12 clear at the edges.
8. In SVG text write `&` as `&amp;` and `<` as `&lt;`.
9. No title inside the drawing. The caption says what it shows. The figure number is added for you.
10. `<marker>` ids only need to be unique inside the section. The tool handles the rest.

**The look:** a calm plate in a good book. Line things up on a grid, equal gaps, lines 1.5 thick, corners `rx="6"`. No shadows, gradients, emoji or logos.

## Colours and what they mean

| Variable | Use for |
|---|---|
| `--ink` | Text and neutral lines |
| `--muted`, `--rule` | Quiet notes, faint lines |
| `--paper`, `--sand` | Neutral fills |
| `--accent`, `--tint-accent` | The thing being taught |
| `--blue`, `--tint-blue` | People, inputs, things that travel |
| `--green`, `--tint-green` | Success, stored, healthy |
| `--red`, `--tint-red` | Failure, blocked, danger |

One accent per drawing where possible. If everything is highlighted, nothing is. Never let colour alone carry the meaning: add a word, because some readers print in black and white or cannot tell red from green.

In a right-to-left book, let the flow run right to left too, and check the result by eye.

## Example 1: a flow

<figure><svg viewBox="0 0 720 150" xmlns="http://www.w3.org/2000/svg" font-size="14" fill="var(--ink)">
<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--ink)"/></marker></defs>
<rect x="20" y="40" width="180" height="70" rx="6" fill="var(--sand)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="110" y="71" text-anchor="middle" font-weight="600">Knead</text>
<text x="110" y="92" text-anchor="middle" font-size="13">strands pull tight</text>
<rect x="270" y="40" width="180" height="70" rx="6" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="360" y="71" text-anchor="middle" font-weight="600">Rest</text>
<text x="360" y="92" text-anchor="middle" font-size="13">strands relax</text>
<rect x="520" y="40" width="180" height="70" rx="6" fill="var(--sand)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="610" y="71" text-anchor="middle" font-weight="600">Roll</text>
<text x="610" y="92" text-anchor="middle" font-size="13">stays thin</text>
<line x1="200" y1="75" x2="266" y2="75" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#arrow)"/>
<line x1="450" y1="75" x2="516" y2="75" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#arrow)"/>
</svg><figcaption>Rest is the step that lets dough stay where you roll it.</figcaption></figure>

## Example 2: before and after

<figure><svg viewBox="0 0 720 200" xmlns="http://www.w3.org/2000/svg" font-size="14" fill="var(--ink)">
<text x="20" y="28" font-weight="600">Nothing in writing</text>
<rect x="20" y="42" width="320" height="136" rx="6" fill="var(--tint-red)" stroke="var(--red)" stroke-width="1.5"/>
<text x="40" y="76">Asha: “You said Friday.”</text>
<text x="40" y="104">Ben: “I said I would try.”</text>
<text x="40" y="150" font-weight="600" fill="var(--red)">Two memories, no proof</text>
<text x="380" y="28" font-weight="600">One signed page</text>
<rect x="380" y="42" width="320" height="136" rx="6" fill="var(--tint-green)" stroke="var(--green)" stroke-width="1.5"/>
<text x="400" y="76">Delivery: Friday 6 March</text>
<text x="400" y="104">Late: 5% off the price</text>
<text x="400" y="150" font-weight="600" fill="var(--green)">Both can point at the answer</text>
</svg><figcaption>What a written contract adds: the same promise, but now it can be checked.</figcaption></figure>

## After drawing

In a right-to-left book, drawings keep left-to-right coordinates: `text-anchor="start"` still starts at the left.

Run `check` for text outside the drawing, small text and fixed colours. Then run `preview` and look at the page: `check` cannot see an arrow that crosses a word or two labels that touch. With no preview, go through each `<text>` and work out by hand whether it fits.
