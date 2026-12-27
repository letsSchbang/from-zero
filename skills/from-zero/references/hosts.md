# Where From Zero runs

Contents: Which one am I in? · Claude Code · Chat on web, desktop, mobile · Cowork · Claude in Chrome · When something is missing · Official pages

App menus change. The facts below were read on the official pages in December 2026. If a learner's screen looks different, trust the screen and open the linked page.

## Which one am I in?

Decide by what you can do, not by the name:

| You have | Then |
|---|---|
| Commands, and files that stay on the learner's computer | Full features |
| Commands in a sandbox, files offered as downloads | Everything, if the packages and a browser are there. Give the files to the learner at the end |
| Pages you can read, but no commands | Teach in chat, in Markdown |

## Claude Code: terminal, desktop Code tab, VS Code, JetBrains

**Install the plugin (recommended).** In a Claude Code session:

```
/plugin marketplace add letsSchbang/from-zero
/plugin install from-zero@from-zero
```

- **Desktop app, Code tab:** press **+** next to the message box, then **Add plugins** (or **Plugins**, then **Browse plugins**).
- **VS Code:** type `/plugins`. Add the repository on the **Marketplaces** tab, then install on the **Plugins** tab.
- **JetBrains:** Claude Code runs in the IDE's terminal, so use the two commands above.
- A plugin installed for your user in the terminal, the desktop app's local sessions or VS Code is available in the other two on that computer.

The skill then appears as `/from-zero:from-zero`, and also starts by itself when a request fits.

**Updates:** automatic updates are off by default for marketplaces like this one. Turn them on in `/plugin`, **Marketplaces**, or update by hand with `claude plugin update from-zero@from-zero` in a shell. If the running session does not show the change, use `/reload-plugins` or restart.

**Without the plugin:** copy the `skills/from-zero` folder to `~/.claude/skills/from-zero` (all projects) or `.claude/skills/from-zero` (one project). It is then `/from-zero`.

**The learner's Chrome:** needs the Claude in Chrome extension, a paid plan (Pro, Max, Ultra, Team or Enterprise) and Claude Code signed in with the same account. Start with `claude --chrome`, or type `/chrome` to connect and see the status. In VS Code, type `@browser` before the request. It does not work with an API key, with Bedrock, Google Cloud or Foundry, or inside WSL. Chrome, Edge, Brave and other Chromium browsers work. When a page needs a login or a CAPTCHA, Claude stops and leaves it to the learner. For this skill, just use another source.

## Claude chat: web, desktop Chat tab, mobile

**Turn on code execution first.** Free, Pro, Max and Ultra: Settings, Capabilities, "Code execution and file creation". Team and Enterprise: an owner controls it.

**Upload the skill:**

1. Make a zip that contains the `from-zero` **folder**, not only the files inside it. The folder name must stay `from-zero`, the same as the skill's name.
2. On claude.ai or in the desktop app: **Plugins** in the sidebar, **Add**, **Upload plugin**, choose the zip. If the sidebar shows **Customize** instead: Customize, Skills, **+**, **Create skill**, **Upload a skill**.
3. Check that its switch is on.

```
from-zero.zip
└── from-zero/
    ├── SKILL.md
    ├── references/
    ├── assets/
    └── scripts/
```

Uploading needs no payment: skills are on the Free plan too. In Team and Enterprise, an owner can turn off uploads. A plugin can also be added from a public GitHub repository: Plugins, **Add**, **Add marketplace**, **Add from a repository**, `letsSchbang/from-zero`. Skills in a plugin work in chat; hooks and sub-agents do not.

Skills enabled on the Claude account also reach Claude Code 2.1.273 or later when signed in with that account.

**On a phone:** code execution works in the iOS and Android apps. The official pages do not describe uploading a skill from the phone, so do it once on the web.

**What is different in chat:**

- **Files:** each up to 30 MB, in or out. Give the learner the PDF or HTML **and** `book.json`, `my-style.md`, `progress.json` and `sections/`, best as one zip.
- **Next time:** do not count on files from an earlier chat being there. Ask the learner to attach that zip, or to keep it in a Claude Project's files. The same is true for `~/.from-zero/`: in chat, "save as my default" means giving them the file.
- **Internet from the sandbox:** Free, Pro, Max and Ultra can install packages from approved sources. Team allows package managers by default. Enterprise has it off by default. Commands in the sandbox may not reach ordinary websites, so check facts with the web search tool.
- **Printing browser:** may be missing. Then deliver the HTML file.
- **Agents:** not in chat. Write one by one.

## Cowork

Cowork is on desktop, web, mobile and the Chrome side panel, and uses the skills and plugins of the Claude account. It can start sub-agents. It reaches a folder on the computer only if the learner connected that folder and the desktop app is open. Run `doctor` before promising a PDF.

## Claude in Chrome

The side panel offers skills: type `/` and choose From Zero. On Max, Ultra and Team (and Pro as it rolls out) the panel runs as a Cowork session, with the account's skills, plugins and connectors. Some Enterprise accounts still have the older panel.

- If you can run commands there, work as in Cowork.
- If you can only read pages, teach in the chat: one short lesson in Markdown, with the sources open next to it. Say that the PDF needs Claude Code, the desktop app or chat with code execution, and offer the Markdown to take there.
- The page the learner is on is a good source to start from. Ask before using what is on a private or signed-in page.

## When something is missing

Say which case it is, in plain words, and carry on.

**No printing browser.** `build` still makes one HTML file with everything inside. "I could not make the PDF here because there is no browser to print with. Open this file in any browser, press Print, and choose Save as PDF." If a browser is in an unusual place, set `FROM_ZERO_BROWSER` to its full path. On a slow machine, `FROM_ZERO_TIMEOUT` gives it more seconds.

**No Python, or an old one.** The tool needs Python 3.10 or newer. `uv` is the easiest way: it fetches the packages by itself. Without it, the tool needs `markdown`, `pypdf`, `pypdfium2` and `pillow`. Ask before installing anything on the learner's computer. If they say no, deliver the section as Markdown.

**No way to save files.** Teach in chat. Use the same method, smaller and spread over several messages: one idea each, one small question at the end, then the recap, sources and terms. Do not print raw SVG code in a chat. Use the app's own way to show drawings if it has one, or a small table or text sketch. At the end, print a short block to copy and bring back:

```
From Zero, my place: [subject], lesson [n], style [preset], language [xx].
Understood: ... Weak: ... I like: ...
```

**No way online.** See `checking.md`. Mark the section `not checked online` and say so.

**The learner is not technical.** Do not show commands. Run them yourself, and say only what they must click.

## Official pages

- Skills in Claude Code: https://code.claude.com/docs/en/skills
- Installing plugins: https://code.claude.com/docs/en/discover-plugins
- Chrome with Claude Code: https://code.claude.com/docs/en/chrome
- Skills in the Claude apps: https://support.claude.com/en/articles/12512180-use-skills-in-claude
- Making and zipping a skill: https://support.claude.com/en/articles/12512198-how-to-create-custom-skills
- Files and code execution: https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude
- Plugins in the Claude apps: https://support.claude.com/en/articles/13837440-use-plugins-in-claude
- Claude in Chrome: https://support.claude.com/en/articles/12012173-get-started-with-claude-in-chrome
- Cowork: https://support.claude.com/en/articles/15520349-use-claude-cowork-on-web-desktop-and-mobile
