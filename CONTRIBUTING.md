# Contributing

Thank you for helping. You do not need to be a programmer. A clear note about a confusing sentence is a real contribution.

## Ways to help

- **Report a mistake.** Say what is wrong, where it is, and link to a source that shows the right answer.
- **Say where you got lost.** Name the term or the step.
- **Improve a language.** Correct a printed label, or offer a set for a new language.
- **Share a teaching style.** A style is one text file.
- **Fix a bug or improve a page.**

[Open an issue](https://github.com/letsSchbang/from-zero/issues) for any of these. For a large change, please open one before you start, so we can agree on the direction.

## Keep private things out

This repository is public. Before you post, remove:

- names, email addresses, passwords and keys
- file paths that show your user name
- pages, text or images from a paid or private course, including a book you made from one

A short example on an open topic is the best way to show a problem.

## What is where

```text
.claude-plugin/              plugin and marketplace details
skills/from-zero/SKILL.md    what Claude reads first
skills/from-zero/references/ longer guides that Claude opens when needed
skills/from-zero/assets/     teaching styles and templates
skills/from-zero/scripts/    the tool that makes the PDF
examples/                    a sample
docs/                        these guides
tests/                       tests for the tool
```

## Rules for changes

**Writing.** Use short sentences and plain words. Explain a term the first time it appears. Do not state a number without a source.

**Skill text.** It must work in Claude Code, the Claude app and Chrome. Name the ability first, such as "a browser tool", then give a tool as an example. Always say what to do when that ability is missing.

**The tool.** It runs on Python 3.10 or newer, on macOS, Windows and Linux. It makes no network calls. So far it has been tested only on macOS, so reports from Windows and Linux help a lot. Error messages should tell a non-programmer what to do next.

**Settings.** A learner should be able to change the result without editing the skill. Existing books should keep working.

**Copyright.** Explain in your own words and link to the source. Do not copy text or images.

## Try your change

From the folder that holds your copy, start Claude Code with it for one session:

```bash
claude --plugin-dir ./from-zero
```

Then, inside the repository, check the plugin files:

```bash
claude plugin validate --strict .
```

If you changed the tool, run its tests:

```bash
uv run tests/test_fromzero.py
```

If you changed how pages look, build a chapter, look at the pages, and add a picture to your pull request.

## Send a pull request

1. Fork the repository and make a branch.
2. Keep to one change.
3. Say what changed, why, and how you checked it. Say what you could not check.

By contributing, you agree that your work is released under the [MIT License](LICENSE).

## For maintainers: making a release

1. Raise `version` in `.claude-plugin/plugin.json`. Without a new number, people who installed the plugin do not get the update.
2. Run the tests and `claude plugin validate --strict .`
3. Make the zip from inside `skills/`, so that the folder `from-zero` sits at the top of it:

   ```bash
   cd skills
   rm -f ../from-zero.zip
   zip -r ../from-zero.zip from-zero -x "*/__pycache__/*" "*.DS_Store"
   ```

4. Check it with `unzip -l ../from-zero.zip`. You should see `from-zero/SKILL.md`. Delete any old zip first, as above: `zip` adds to an existing file and keeps what you removed.
5. Attach it to the GitHub release as `from-zero.zip`. The download link in the README depends on that exact name. Do not commit the zip.
