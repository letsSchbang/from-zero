# Make it yours

The easy way is to tell Claude. For example:

```text
Shorter chapters. Use cricket examples. Black and white, so I can print it.
```

Claude changes the settings for you. Then say `save this as my default` if you want the same for your next book.

The rest of this page is for people who like to see the settings or change them by hand.

## Where settings live

Each book has its own folder:

```text
my-book/
  book.json            settings
  my-style.md          how you want to be taught, in your own words
  progress.json        what you read and what you got wrong
  glossary.json        optional changes to the glossary
  sections/            one file per chapter
  out/                 your finished PDF and web pages
```

Your personal defaults live in your home folder, outside the plugin, so updates do not remove them:

```text
~/.from-zero/defaults.json    the same settings as book.json
~/.from-zero/my-style.md      your usual style
~/.from-zero/presets/         teaching styles you wrote
```

When two places disagree, the strongest wins, in this order: what you tell Claude now, the book folder, your defaults, the teaching style, the built-in choices.

In the Claude app, files do not stay between chats. Keep your book folder and attach what you need next time.

## Describe your style in plain words

`my-style.md` is an ordinary text file. It wins over the skill's own guide. For example:

```text
Keep sentences short.
Use examples from cooking.
Do not use sports examples.
Always show the wrong way first, then the right way.
Skip the exam tips.
```

After the first chapter, tell Claude what you liked and what you did not. It saves that here.

## Pick a teaching style

| Style | Good for |
| :-- | :-- |
| `exam` | Passing a test |
| `work` | Using it in your job |
| `curious` | Understanding for its own sake. This is the default |
| `child` | A young reader |

To make your own, ask Claude: `Make a teaching style for my night-school class and save it.` It becomes a text file in `~/.from-zero/presets/`.

## Settings in book.json

Only `title` is required. Leave out anything you do not need.

```json
{
  "title": "How Money Works",
  "language": "en",
  "preset": "curious",
  "learner": {
    "goal": "Understand the news",
    "level": "beginner",
    "knows": "Basic arithmetic",
    "depth": "short",
    "examples": "everyday shopping"
  },
  "include": { "questions": true, "glossary": true },
  "design": { "theme": "ink", "page": "A4" }
}
```

| Setting | Choices |
| :-- | :-- |
| `title`, `subtitle`, `author`, `date`, `kicker`, `edition` | Text for the cover. The kicker is the small line above the title |
| `language` | A language code such as `en`, `hi` or `fr` |
| `direction` | `ltr`, or `rtl` for languages written right to left |
| `preset` | `exam`, `work`, `curious`, `child`, or your own |
| `learner.goal`, `learner.knows` | Why you are learning, and what you know already |
| `learner.level` | `beginner`, `some` or `advanced` |
| `learner.depth` | `short` or `full` |
| `learner.voice`, `learner.examples` | The tone you like, and where examples should come from |
| `sources`, `trusted_sites` | What to cover, and which sites to trust for facts |
| `include` | Turn `diagrams`, `recap`, `questions`, `glossary` and `sources` on or off |
| `design` | Theme, page size, fonts and colours, described below |
| `labels` | The words printed on the page, for translation |

## Change the look

| Theme | Looks like |
| :-- | :-- |
| `cloth` | A cloth-bound book. This is the default |
| `ink` | Black and white, kind to printers |
| `bright` | Stronger colours |

Pages can be `A4` or `Letter`.

You can replace any font or colour and keep the rest of the theme:

```json
{
  "design": {
    "theme": "cloth",
    "page": "Letter",
    "fonts": { "title": "Georgia", "body": "Georgia" },
    "colors": {
      "accent": "#7a3b2e",
      "paper": "#ffffff",
      "covers": [["#23395b", "#d8b46a"]]
    }
  }
}
```

A colour can be a code such as `#7a3b2e` or a name such as `navy`.

- **Fonts:** `title`, `body`, `label` and `code`. Use fonts that are on your computer.
- **Colours:** `ink`, `muted`, `rule`, `paper`, `accent`, `blue`, `green`, `red`, `sand`, `tint-accent`, `tint-blue`, `tint-green` and `tint-red`.
- **Covers:** pairs of colours, first the cloth, then the foil lettering.

Diagrams use the same colours, so they change with the theme.

## Use another language

Say which language you want. The labels printed on the page are ready in English, Hindi, Marathi, Spanish, French, German, Portuguese and Arabic, and Chinese, Japanese and Korean text can be printed too. For other languages, Claude translates the labels and saves them in your book.

To change a label yourself:

```json
{
  "labels": {
    "contents": "What is inside",
    "keep": "Remember this"
  }
}
```

The labels are `contents`, `section`, `figure`, `glossary`, `term`, `meaning`, `sections`, `see`, `answers`, `terms`, `keep`, `glossary_intro`, `glossary_question`, `terms_lesson` and `checked`.

Four of them are also headings that the tool looks for inside your chapters: `keep`, `answers`, `terms` and `terms_lesson`. If you change one, use the same words in the chapters, or ask Claude to do it.

## Change the structure

A full chapter normally goes in this order:

1. Start from something that already works
2. The problem
3. Build it yourself first
4. Everything in this section
5. What it does for you, and what stays yours
6. Trade-offs
7. Using it, or the exam angle
8. Patterns
9. How it connects to other chapters
10. One-page recap
11. Practice questions and answers
12. Sources
13. Terms

A short lesson keeps the opening parts, the recap, a few questions, the sources and the terms.

Ask for a different order, or leave parts out: `Put the recap first and drop the patterns part.`

## Edit a chapter by hand

Chapters are plain text files in `sections/`. Change one, then ask Claude to `build my book again`.

A book with one chapter has no separate glossary, because its terms are already at the end. If two chapters define a term differently, `glossary.json` lets you choose the wording:

```json
{
  "overrides": {
    "Router": { "meaning": "A device that passes data between networks." }
  },
  "skip": ["Computer"]
}
```
