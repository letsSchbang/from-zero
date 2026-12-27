# From Zero

**Nothing assumed. Everything explained.** Pick any subject. Get a quick lesson, study notes or a whole book.

![From Zero. Nothing assumed. Everything explained. Four sample book covers.](docs/images/hero.png)

From Zero is a skill for Claude. Tell it what you want to understand: a subject, a skill, a document, a link, or one confusing idea.
It starts from what you already know and explains every new term.
You choose what you get back: a quick lesson, study notes, a quiz or a whole book, as a print-ready PDF.

## What you get

![Four pages of the sample: cover, contents, a page with a diagram, and practice questions](docs/images/pages.png)

- Chapters that each answer one question, with diagrams drawn for that chapter.
- A one-page recap, practice questions with answers, and a list of sources.
- In a book of several chapters, a glossary that gathers every term.
- A cover, contents, page numbers and links you can click.
- A record of what you have read and what you got wrong, so you can go back to it.

It works for any subject, and you can ask for it in any language.

## Try it

Once it is [installed](#install), type one of these to Claude:

```text
Teach me how electricity reaches my house. I am a complete beginner. One short lesson.
```

```text
Turn this PDF into a book I can study from. I have an exam in March and I know nothing yet.
```

Attach your PDF to the second one. Claude asks a few short questions, shows you a table of contents and a size estimate, and waits for your yes. Then it writes one chapter first, so you can change the style before it writes the rest.

While you study, you can say:

| Say this | What happens |
| :-- | :-- |
| `next` | Moves to the next chapter, or one worth revisiting |
| `explain voltage again` | Explains it from a new angle, with a new comparison |
| `quiz me` | Asks questions, starting with your weak spots |
| `I got this wrong` | Notes it, so it comes back later |
| `make it simpler, with cooking examples` | Changes how your book is written |
| `save this as my default` | Uses that style for your next book too |

## Install

Pick the place where you use Claude. Every step, with fixes for common problems, is in the [install guide](docs/install.md). It also lists [what has not been tested yet](docs/install.md#what-has-been-tested): Windows, Linux, uploading to the Claude app, and the Chrome side panel.

### Claude Code in the terminal

Type these inside Claude Code, one at a time:

```text
/plugin marketplace add letsSchbang/from-zero
```

```text
/plugin install from-zero@from-zero
```

### Claude Code in VS Code

1. Type `/plugins`, open the **Marketplaces** tab and add `letsSchbang/from-zero`.
2. On the **Plugins** tab, find `from-zero`, click **Install** and choose **Install for you**.

### The Claude app: web and desktop

1. Download [from-zero.zip](https://github.com/letsSchbang/from-zero/releases/latest/download/from-zero.zip). Do not unzip it.
2. Open [your skills](https://claude.ai/customize/skills/yours), select **Add**, then **Upload skill**, and choose the file. If you only see **Upload plugin**, use that.

Code execution must be on in Claude's settings. It usually is.

### The Code tab in the desktop app

If you installed it in the terminal on the same computer, it is already there. If not, follow the Claude app steps above. Local sessions in the Code tab also load the skills on your Claude account. You only need one of the two.

### Claude in Chrome

There is nothing separate to install. Add the skill to your Claude account with the Claude app steps, then type `/` in the Chrome side panel to find it. This needs the newer side panel, which [depends on your plan](docs/install.md#claude-in-chrome). Expect lessons in the chat there. Use Claude Code when you want the PDF.

## How it teaches

1. **Start with something that already works.** Each chapter opens with a thing you know.
2. **Show the problem.** You see what goes wrong before you see the fix.
3. **Build it yourself first.** You reach the idea in small steps, then learn its proper name.
4. **Define every term** in plain words, the first time it appears.
5. **Finish with practice.** A recap, questions and answers.

## Make it yours

Tell Claude what you want in plain words. You do not need to edit any files.

- **Teaching style:** exam, work, curious or child. You can also write your own.
- **Depth:** a short lesson or full chapters.
- **Language:** any. The printed labels are ready in eight languages, and Claude fills in the rest.
- **Structure:** reorder the parts of a chapter, or leave some out.
- **Look:** three themes, with your own colours, fonts and page size.

In Claude Code, your saved defaults live outside the plugin, so an update does not remove them. The [customize guide](docs/customize.md) has every setting.

## See a sample

[How the internet works](examples/how-the-internet-works/) is a small sample made with From Zero. Have a look before you install anything.

## How facts are checked

Claude looks things up in official documentation and primary sources. It uses your Chrome if the Claude extension is connected, and web search if it is not. Each chapter lists its sources and the month it was checked. A second pass checks the facts again and solves every practice question without looking at the answers.

If Claude has no web access, the chapter says it was not checked online. If something could not be confirmed, the chapter says that too.

## What it cannot promise

- **It can be wrong.** Checking lowers the number of mistakes. It does not remove them. For health, law, money or safety, use the sources and ask a professional.
- **A full book uses a lot of your Claude usage.** You see an estimate first. Start with one short lesson.
- **The PDF needs a browser and Python** where Claude is running. Without a browser you get a web page that you can print to PDF yourself. Without Python, you get the lesson in the chat.
- **The Claude app does not keep your files between chats.** Save the files it gives you, and attach them next time to continue.

## Your material and copyright

From Zero uses your material as a list of what to cover. It explains in its own words and does not copy the text or images. If your course is paid or private, the book is for your own study. Please do not publish it or pass it on.

## Why it exists

It began with a beginner on a cloud course. The lessons kept using terms that nobody had explained, and each one made the next harder to follow.

So the beginner worked out a method with Claude: start from something familiar, show the problem, and never use a word before explaining it. That method produced a book of more than 1,300 pages that explains every term.

From Zero is that method, made to work for any subject.

## Planned for later

- Flashcards
- Audio
- Onboarding for teams

None of these exist yet.

## Need help?

Write to Nikhil Mishra at [nikhil.mishra@schbang.com](mailto:nikhil.mishra@schbang.com), or [open an issue](https://github.com/letsSchbang/from-zero/issues). Say where you use Claude and what you saw. An issue is public, so leave out anything private.

## Contributing

Corrections, translations and new teaching styles are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md).

## Credit and license

Created by Nikhil Mishra at Schbang. Released under the [MIT License](LICENSE).
