# How to teach

Contents: The reader · One idea at a time · Terms · Analogies · Section structure · Short lessons · Examples by subject · Plain writing · Special forms · Before you call it done

The learner's `my-style.md` wins over anything here.

## The reader

Assume an intelligent person who has never met this subject, is a little tired, and has nobody to ask. They read this instead of taking the class, so the page has to answer the question they would have asked.

- Take nothing for granted. "Obviously", "simply" and "as you know" tell a beginner that they are the problem.
- They have read the earlier sections but remember about half. When an old term returns, add a half-line reminder: "a *tort* (a wrong you can sue over, Section 2)".
- Level changes where you start, not how clear you are. `beginner`: from zero. `some`: skip the ground floor, but still define terms. `advanced`: move fast and spend the space on trade-offs, edge cases and open questions.

## One idea at a time

For each idea, in this order:

1. **Why** it exists. What was hard, slow or impossible before it?
2. **What** it is, in one plain sentence.
3. **How** it works, step by step.
4. **A small example** with real names and real numbers.
5. **What goes wrong without it.** This is the part most books skip and the part people remember.

Example, from cooking, for "resting dough":

> When you mix flour and water, proteins in the flour link into stretchy strands called *gluten*. Kneading pulls those strands tight, like a stretched rubber band. Rest is time for them to relax. Roll a pizza base straight after kneading and it springs back to a small thick disc. Cover the same ball, wait, and it rolls out thin and stays there. If your dough keeps shrinking, it usually needs time, not more force.

Why, what, how, example and failure all fit in six sentences. Not every idea needs five separate paragraphs, but every idea needs the five answers.

Give the reason behind each rule or limit. If there is no reason and it is only something to memorise, say so. That is a relief to read.

If understanding needs something the source skips, teach it anyway.

## Terms

- Define each term, short form and symbol **before** its first use: what it is, why it exists, a tiny example. Do this even for basic ones.
- Spell out a short form the first time: "GDP (gross domestic product: the value of everything a country makes in a year)".
- One name for one thing. If a field uses two names, give both once, then pick one.
- If defining a word needs another new word, you started too high. Go down a step.
- Every defined term also goes in the terms table at the end, in the same meaning.

## Analogies

An analogy opens the door. It is not the room. Use one for each hard idea, in two moves:

1. The everyday picture.
2. The same thing said precisely, without the picture, including where the picture stops being true.

> **In plain words:** An enzyme is like a key that opens one kind of lock, again and again, without wearing out. Precisely: an enzyme is a protein whose shape fits particular molecules and speeds up one reaction between them, without being used up. The picture is too stiff, though: a real enzyme bends a little to fit.

Choose analogies from the learner's own life when `learner.examples` or `my-style.md` tells you about it. Do not stack two analogies for one idea; the reader then has to reconcile them. Check that the picture does not suggest the opposite of the point: a "net" that must hold gas makes people think of holes.

## Section structure

Default order for a full section. The learner may change it, and headings that make no sense for a subject may go.

| Heading | What it does |
|---|---|
| `## 0. Start from something that already works` | An ordinary scene the reader already understands |
| `## 1. The problem` | Where that scene breaks. The reader should want the answer |
| `## 2. Build it yourself first` | Solve it with common sense, step by step, before naming the official solution. Ends with the one idea to keep |
| `## 3. Everything in this section` | The full content, as `### 3.1`, `### 3.2` and so on, in the order of the plan |
| `## 4. What it does for you, what stays yours` | Rename to fit: "What the law decides, what the judge decides"; "What the recipe fixes, what you judge by eye" |
| `## 5. Trade-offs` | What you gain, what you pay, when not to use it |
| `## 6. Using it` | A first real task. With the exam preset: "Exam angle" |
| `## 7. Patterns` | 3 to 8 ideas that return elsewhere: the pattern, here, in everyday life |
| `## 8. Connects to` | Earlier and later sections, and why they matter to each other |
| `## 9. One-page recap` | Key ideas, numbers to remember, easy mix-ups. Fits one page |
| `## 10. Practice questions` | Then `### Answers`. See `questions.md` |
| `## Sources` | Links, with what each one supported |
| `## Terms from this section` | The two-column table |

"Build it yourself first" is the heart of the method. For music: you have a few notes that sound good together; try to write down which ones, and you have invented a scale. For law: two neighbours share a well and argue; write rules to stop the argument, and you have invented easements. When the official name arrives, the reader thinks "oh, that is just the thing I made".

Turn off any part through `include` in `book.json`: diagrams, recap, questions, glossary, sources.

**Length** is whatever full coverage needs. A full section has often run to about 40 pages for a dense technical subject; a gentle subject may need half. Never pad, never skip.

## Short lessons

`depth: short` is one lesson of about 8 to 12 pages: parts 0 to 3, a recap, 3 to 5 questions, sources, terms. Start from `assets/lesson.md`. Teach fewer ideas at the same quality. Do not squeeze ten ideas into one line each: that is a list, not a lesson. Say at the end what was left out and offer it as the next lesson.

## Examples by subject

A subject has its own idea of "a small example". Use it.

| Subject | A good small example |
|---|---|
| Cooking, crafts | One dish or object made start to finish, and the same one failing |
| Music | A tune most people know, written so it can be sung or tapped |
| Law | A short dispute between two named people, both sides argued, then the rule |
| Biology, health | One cell, organ or patient-free story followed over time |
| Maths | Numbers first, then letters. Do it by hand once |
| Code | The smallest program that runs, its exact output, then one change |
| History | One person's day, or one decision with what they knew then |
| Language | One real exchange, then the rule behind it |
| Business | One small shop with real sums |

Where experts disagree, say who holds which view and why. Do not present one side as settled.

## Plain writing

- Short sentences. Everyday words. "Use", not "utilise".
- No hype, no filler, no "let's dive in", no emoji, no "it's not just X, it's Y". Few long dashes.
- A short story beats a list. Bullets are for real lists. Tables are for comparing, after the idea is understood.
- Vary the page: prose, then a figure, box or table. A page of only bullets is hard to learn from.
- No more than four columns in a table.
- Speak to "you". Do not praise the reader and do not joke at their cost.

**Other languages:** write directly in the language, in the way a good teacher in that language speaks. Keep the original English term in brackets the first time if the learner will meet it in exams or tools. Use examples, names, money and units from the learner's place.

## Special forms

The tool gives these a special look only when they are written exactly so. When the book is not in English, use the translated word from the book's labels (see `customizing.md`).

**Front matter.** Simple `key: value` lines. Only `title` is required. Do not write a `#` heading in the body; the title comes from here.

```
---
title: Names and addresses
question: How does a name become an address?
tag: Chapter 3
checked: December 2026
break_before: Practice questions, One-page recap
blue_boxes: Exam note
---
```

- `question`: the one question this section answers. It is printed on the cover.
- `tag`: a small label, such as the chapter of the source.
- `checked`: the month the facts were checked, or `not checked online`.
- `break_before`: headings that start a new page, by their text without the number. Left out, the tool knows only the English names of the recap, the practice questions and "Everything in this section". In another language, list the translated headings.
- `blue_boxes`: box labels that should be blue instead of sand. None are blue unless you list them.

**Headings:** `## 3. Title`, `### 3.2 Title {small tag}`, `####` for smaller parts. The part in braces becomes a small tag, good for page numbers of the source.

**Pull quote,** once per section, as its own paragraph at the end of part 2:

```
**The one idea to keep:** Rest is an ingredient.
```

**Boxes.** Any label works. Keep each under about nine lines and never more than two in a row:

```
> **In plain words:** ...
> **Watch out:** ...
> **Mini-story:** ...
> **Good to know:** ...
> **Could not confirm:** ...
```

Put a blank line between two boxes, or they join into one.

**Options** in a question: list items that start with `A.` to `F.`:

```
- A. Knead it for longer
- B. Let it rest
```

**Answers:** `### Answers` starts a new page in the answers style.

**Terms:** exactly two columns, one sentence each, no `|` inside a cell. The glossary is built from this:

```
## Terms from this section

| Term | Plain meaning |
|---|---|
| Gluten | Stretchy strands that form when flour meets water. |
```

**Page break,** with a blank line before and after: `<div class="pagebreak"></div>`

**Links.** Inside the section: `[text](#1-the-problem)`. To another section: `[text](03-slug.md)`. Links between sections work in the book; in a single section PDF they print as plain text.

**Formulas.** There is no maths typesetting. Use plain characters (×, ÷, ², √), `<sub>` and `<sup>`, or draw it.

**Number columns** in a table: `|---:|` lines them up on the right.

**Pictures** the learner owns or may use: `![What it shows](file.png "Caption")`, next to the section file. Without the caption there is no figure number. Pictures from the internet are refused; draw a diagram instead.

**Markdown habits:** a blank line before every list and table. Indent nested lists by four spaces. Write long sections in several steps so nothing is cut off.

## Before you call it done

Read the section once as the learner:

- Is any word used before it is explained?
- Does each idea have a why and an example?
- Could a friend repeat the one idea to keep?
- Go through the plan or the source point by point. Is each one taught, not only named?
- Is there a sentence that says nothing? Delete it.
