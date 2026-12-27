# Changing anything

Contents: Where a change goes · my-style.md · Presets · book.json · Look · Languages · Order of sections · Save as my default

The learner should never have to edit a file. They say what they want, you change the right file, rebuild, and tell them what changed.

## Where a change goes

| They say | Change |
|---|---|
| "Shorter sentences", "more stories", "explain like I'm a nurse" | `my-style.md` |
| "Exam style", "for a ten-year-old" | `preset` in `book.json` |
| "In Marathi" | `language`, and `labels` if needed |
| "Black and white", "bigger page", "dark green" | `design` |
| "No questions", "leave out the diagrams" | `include` |
| "Short version" | `learner.depth` |
| "Do this for every book" | `~/.from-zero/` |
| "This word is wrong in the glossary" | the section's terms table, or `glossary.json` |

Strongest first: what they say now, the book's folder, `~/.from-zero/`, the preset, this skill. Two of these disagree? The stronger one wins. Say so if it could surprise them.

A new look needs only a rebuild. A new style, level or language means rewriting: give the size first (`estimate`) and ask which sections. Keep the old files until they are happy with the new ones, for example in `sections-old/`.

## my-style.md

Plain words about how this person learns. It wins over `teaching.md`. Template: `assets/my-style.md`.

- Write in the learner's words, dated, one line per wish.
- Add to it whenever they react: "too many boxes", "I loved the well story".
- If a new wish cancels an old one, delete the old one.
- No private details: how they learn, not who they are.
- It cannot switch off the hard rules in `SKILL.md`, such as checking facts.

## Presets

A preset is a Markdown file of teaching choices. It does not change the look.

| Preset | For |
|---|---|
| `exam` | Passing a test |
| `work` | Doing the job soon |
| `curious` | Understanding for its own sake. The default |
| `child` | Roughly 7 to 12, often read with an adult |

They live in `assets/presets/`. A learner's own presets live in `~/.from-zero/presets/NAME.md` and are used with `"preset": "NAME"`. If a personal one has the same name as a built-in one, the personal one wins. To make one, copy the closest preset, change it with the learner, and save it there. Presets can be mixed in words: "exam, but with the stories of curious" goes in `my-style.md`.

## book.json

Everything is optional except `title`. Template: `assets/book.json`. JSON allows no comments, so the meanings are here.

| Key | Meaning |
|---|---|
| `title`, `subtitle`, `author`, `date`, `kicker`, `edition` | Words on the cover. `kicker` is the small line above the title. `author` only if the learner wants a name printed |
| `language` | Code such as `en`, `hi`, `mr`, `es`, `ar`, `ja` |
| `direction` | `ltr`, or `rtl` for Arabic, Hebrew, Urdu and Persian |
| `preset` | See above |
| `learner.goal` | What they want to be able to do |
| `learner.level` | `beginner`, `some`, `advanced` |
| `learner.knows` | What to build on |
| `learner.depth` | `short` or `full` |
| `learner.voice` | "Calm", "like a coach" |
| `learner.examples` | Worlds to take examples from: "cricket, my bakery" |
| `sources` | Files and links to work from |
| `trusted_sites` | Sites to check first |
| `include` | `diagrams`, `recap`, `questions`, `glossary`, `sources`: `true` or `false` |
| `design` | See below |
| `labels` | Printed words, for translation |

An unknown key gives a warning, and a wrong type gives an error. Run `check` after editing.

## Look

- `design.theme`: `cloth` (warm paper and cloth covers, the default), `ink` (black and white, saves printer ink), `bright` (clear colours, good for children).
- `design.page`: `A4` or `Letter` (United States and Canada).
- `design.fonts`: `title`, `body`, `label`, `code`. Fonts must be installed on the computer that prints. Leave them empty for safe choices.
- `design.colors`: change any of `ink`, `muted`, `rule`, `paper`, `accent`, `blue`, `green`, `red`, `sand`, `tint-accent`, `tint-blue`, `tint-green`, `tint-red`, and `covers`, a list of `[cloth, foil]` pairs, used for the section covers.

```json
"design": {
  "theme": "cloth",
  "colors": { "accent": "#1f6f5c", "tint-accent": "#dcebe6", "covers": [["#1f3d36", "#e8d9b0"]] }
}
```

When you change a strong colour, change its tint too. Text must stay easy to read: dark on light, and light foil on dark cloth. Look at a `preview` before saying it is done.

A company's logo and colours are fine for the company's own people. Do not make a book look as if it came from an organisation it did not come from.

## Languages

1. Set `language` and, for right-to-left, `direction`.
2. The printed words (Contents, Figure, Answers and so on) come ready in English, Hindi, Marathi, Spanish, French, German, Portuguese and Arabic. For any other language, fill in `labels`: `contents`, `section`, `figure`, `glossary`, `term`, `meaning`, `sections`, `see`, `answers`, `terms`, `keep`, `glossary_intro`, `glossary_question`, `terms_lesson`, `checked`, `not_checked`.
3. **Four labels are also signals the tool looks for in the text**: `keep`, `answers`, `terms`, and `terms_lesson` in a one-lesson book. The section must use exactly the same words as the book's labels, or the pull quote, answers page and glossary will not work. (The English words also work in every language.) `init` writes them into `book.json` for the languages that come ready, and prints them: copy them from there. For any other language, write them yourself:

```json
"language": "ja",
"labels": { "keep": "覚えておきたい一つのこと", "answers": "答え", "terms": "この章の用語" }
```

```
**覚えておきたい一つのこと:** ...
### 答え
## この章の用語
```

4. Translate the section headings, and use the translated ones in `break_before`.
5. Write directly in the language. Ask how formal it should be if the language has a choice ("tú" or "usted", "तू" or "आप").
6. Look at a preview for missing letters (empty squares), text that runs the wrong way, and words too long for their box in diagrams.
7. If you are less sure of a language, say so, and suggest that a native speaker reads one section.

**One language per book.** Do not put sections in different languages into one book: the pull quotes, answers and glossary of the other language are not recognised, and right-to-left text is laid out wrongly. Make one book per language. Single words or short quotes from another language are fine.

## Order of sections

The order of headings inside a section is free. If the learner wants questions first or no "Trade-offs", write that in `my-style.md` and follow it. Keep the exact special forms, because the tool needs them, and number the `##` headings again from the start.

## One black-and-white copy

For a single printout, set `design.theme` to `ink`, `build`, copy the PDF under another name, then set the theme back and `build` again. Change the book for good only if they want that.

## Save as my default

"Save this as my default" means every future book starts this way.

1. Make `~/.from-zero/` if it is missing.
2. Put the settings that fit any book in `defaults.json`: `language`, `direction`, `preset`, `design`, `include`, `labels`, `trusted_sites`, and `learner.voice`, `learner.examples`, `learner.level` if they want. Leave out what belongs to one book: `title`, `subtitle`, `date`, `edition`, `sources`, `learner.goal`, `learner.knows`.
3. Put the lines from `my-style.md` that are about the person, not the subject, in `~/.from-zero/my-style.md`.
4. If the look was changed for one printout only, such as black and white, ask whether the default should include it.
5. If files exist there, show what will change and keep the rest.
6. Read back what you saved in one or two lines.

It sits outside the skill, so updates do not remove it. In an app that does not keep files, give them the two files and ask them to attach them next time.

"Forget my defaults": show what is there, ask once, then remove it.
