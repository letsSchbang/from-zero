# Install From Zero

Steps checked against the official Claude documentation in December 2026. Menus change, so each section links to the page it came from. Some of these steps have not been tried yet: see [what has been tested](#what-has-been-tested).

| Where you use Claude | How to install | What you get |
| :-- | :-- | :-- |
| [Claude Code, terminal](#claude-code-in-the-terminal) | Two commands | Everything, including PDF |
| [Claude Code, VS Code](#claude-code-in-vs-code) | Plugins dialog | Everything, including PDF |
| [Claude Code, JetBrains](#claude-code-in-jetbrains) | Two commands | Everything, including PDF |
| [Desktop app, Code tab](#the-code-tab-in-the-desktop-app) | Terminal install, or your Claude account | Everything, including PDF |
| [Claude app, web and desktop](#the-claude-app) | Upload a zip, or add from GitHub | PDF if the app's workspace has a browser, otherwise a page you can print |
| [Claude in Chrome](#claude-in-chrome) | Through your Claude account | Lessons in the chat |

A plugin or skill is a set of instructions and scripts that Claude can run. Only install ones you trust. You can read all of From Zero in this repository first.

## Claude Code in the terminal

You need [Claude Code](https://code.claude.com/docs/en/quickstart) installed and signed in. You also need [Git](https://git-scm.com/downloads), which Claude Code uses to download From Zero.

1. Start Claude Code by typing `claude`.
2. Tell it where From Zero lives:

   ```text
   /plugin marketplace add letsSchbang/from-zero
   ```

3. Install it:

   ```text
   /plugin install from-zero@from-zero
   ```

   Newer versions install it for you straight away. If yours asks where to install it, choose **Install for you (user scope)** to have it in every folder.

4. If you see `Run /reload-plugins to apply`, type `/reload-plugins`.

To check, type `/` and look for `/from-zero:from-zero`. You can pick it there, or just ask Claude to teach you something.

The same two steps work from your normal shell, outside Claude Code:

```bash
claude plugin marketplace add letsSchbang/from-zero
claude plugin install from-zero@from-zero
```

If Claude Code was already open, type `/reload-plugins` there afterwards.

Source: [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)

## Claude Code in VS Code

1. In the Claude Code panel, type `/plugins` to open **Manage plugins**.
2. Open the **Marketplaces** tab and add `letsSchbang/from-zero`.
3. Open the **Plugins** tab, search for `from-zero` and click **Install**.
4. Choose **Install for you**.

Source: [Install and manage plugins](https://code.claude.com/docs/en/plugins/install#manage-plugins-in-vs-code)

## Claude Code in JetBrains

The JetBrains plugin runs Claude Code in the IDE's terminal, so you need Claude Code itself installed too. Follow the [terminal steps](#claude-code-in-the-terminal) there.

Source: [JetBrains IDEs](https://code.claude.com/docs/en/jetbrains)

## The Code tab in the desktop app

There are two ways. Use one, not both, or From Zero will be listed twice.

**If you also use Claude Code in a terminal on this computer,** follow the [terminal steps](#claude-code-in-the-terminal). A plugin installed for you (user scope) is available in the desktop app's local sessions too. Once you have added From Zero's marketplace, you can also install it in the app: click **+** next to the prompt box, then **Add plugins** (or **Plugins**, then **Browse plugins**).

**If you do not use a terminal,** add From Zero to your Claude account with the [Claude app steps](#the-claude-app). Local sessions in the Code tab load the skills on your account.

Your organization can turn account skills off. If so, use the terminal way or ask your admin.

Sources: [Desktop app](https://code.claude.com/docs/en/desktop), [Install and manage plugins](https://code.claude.com/docs/en/plugins/install#choose-an-install-scope)

## The Claude app

This is Claude at claude.ai or in the desktop app. Skills are available on Free, Pro, Max, Ultra, Team and Enterprise plans.

**First, check code execution.** It is usually on already. Go to **Settings > Capabilities** and look for **Code execution and file creation**. It may be called **Create and edit files**. On Team and Enterprise plans, an owner controls this.

**Then add the skill with the zip:**

1. Download [from-zero.zip](https://github.com/letsSchbang/from-zero/releases/latest/download/from-zero.zip) from the [Releases page](https://github.com/letsSchbang/from-zero/releases). Do not unzip it. The files named "Source code" are something else.
2. Open [your skills](https://claude.ai/customize/skills/yours). In the desktop app, select **Customize**, then **Skills**. If your sidebar shows **Plugins**, select that.
3. Select **Add**, then **Upload skill**. If the menu does not show it, select **Upload plugin**. Older menus have a **+** button, then **Create skill**, then **Upload a skill**.
4. Choose `from-zero.zip`. If you see an **Upload** button, select it.
5. Make sure the skill is turned on.

**Or add it from GitHub.** This way needs no download, and new versions can come from GitHub without uploading again.

1. Open [the plugins page](https://claude.ai/customize/plugins).
2. Select **Add**, then **Add marketplace**, and enter `letsSchbang/from-zero`.
3. Find `from-zero` in the list, select it, then select **Add**.

Use the zip or GitHub, not both.

Now start a new chat and ask Claude to teach you something.

**Keep your files.** The app does not keep them between chats. Download what Claude gives you, including `progress.json`. Attach those files next time and say you want to continue.

Sources: [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude), [Create custom skills](https://claude.com/docs/skills/how-to#upload-the-skill), [Plugins](https://claude.com/docs/plugins/overview#find-and-add-a-plugin), [Create and edit files](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude)

## Claude in Chrome

Chrome can help in two different ways.

### Learn inside the Chrome side panel

The newer side panel runs as a Claude Cowork session, and the official guide says your skills work there.

1. Add From Zero to your Claude account with the [Claude app steps](#the-claude-app).
2. Open the Claude side panel in Chrome and type `/` to find the skill.

In December 2026 the newer panel was available on Max, Ultra and Team plans. It was still reaching Pro plans, and Enterprise plans need an admin to turn it on. The official guide does not say whether the panel can run scripts, so expect lessons in the chat and not a PDF.

### Let Claude Code check facts in Chrome

From Zero can read official documentation in your own Chrome while it writes. This needs a paid Claude plan and a sign-in with your Claude account.

1. Install the [Claude in Chrome extension](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn).
2. Start Claude Code with `claude --chrome`. In VS Code, type `/chrome` to check the connection, or put `@browser` before your request.

This is optional, and it does not work inside WSL on Windows. Without it, Claude uses web search.

Sources: [Get started with Claude in Chrome](https://support.claude.com/en/articles/12012173-get-started-with-claude-in-chrome), [Use Claude Code with Chrome](https://code.claude.com/docs/en/chrome)

## What the PDF needs

This applies to Claude Code, where the PDF is made on your computer.

- **Python 3.10 or newer.**
- **A browser:** Chrome, Chromium, Edge or Brave.
- **uv**, which is recommended. It fetches the few Python packages for you. See [how to install uv](https://docs.astral.sh/uv/getting-started/installation/).

If you are not sure what you have, ask Claude: `Check that From Zero can make PDFs on this computer.` It runs a check and tells you in plain words what to fix.

Without a browser you still get a web page. Open it, choose **Print**, then **Save as PDF**.

## Update

**Terminal:** type `/plugin`, open the **Marketplaces** tab, select `from-zero` and choose **Update marketplace**. You can turn on automatic updates in the same place. They are off by default. From your shell, use:

```bash
claude plugin update from-zero@from-zero
```

Then type `/reload-plugins`, or start a new session, to use the new version.

**VS Code:** type `/plugins`, open **Marketplaces** and click the refresh icon. This refreshes the list. If you still have the old version, run the command above in a terminal.

**Claude app, zip:** delete the old skill, then download the new zip and upload it.

**Claude app, GitHub:** on the plugins page, select **Check for updates** for the marketplace. You can also turn on **Sync automatically**.

In Claude Code, your saved style and defaults are in a folder called `.from-zero` in your home folder. Updates do not touch it.

## Remove

**Terminal:** type `/plugin uninstall from-zero@from-zero`. From your shell, use `claude plugin uninstall from-zero@from-zero`.

**VS Code:** type `/plugins` and uninstall it from its row.

**Claude app, zip:** open [your skills](https://claude.ai/customize/skills/yours), select From Zero, then **...** and **Delete**.

**Claude app, GitHub:** open [your plugins](https://claude.ai/customize/plugins/yours), select From Zero, open its menu and select **Remove**.

Your books stay where they are. To remove your saved defaults as well, delete the `.from-zero` folder.

## If something goes wrong

| What you see | What to try |
| :-- | :-- |
| `/plugin` is not recognised | Update Claude Code, then start it again |
| `claude` or `git` is not found | Install [Claude Code](https://code.claude.com/docs/en/quickstart) or [Git](https://git-scm.com/downloads), then open a new terminal |
| The skill is not in the `/` list | Type `/reload-plugins`, or start a new session |
| The zip will not upload | Use `from-zero.zip` from Releases, not "Source code", and do not unzip it |
| There is no upload option | On Team and Enterprise plans, an owner may need to allow uploads |
| You get a web page and no PDF | No browser was found. Print the page to PDF, or install one of the browsers above |

## What has been tested

Tested in December 2026 on a Mac, with Claude Code 2.1.358: the plugin files pass the official check, and the shell commands add, install and uninstall From Zero, and installing it from GitHub works. The tool from the zip made a PDF.

Not tested yet:

- Windows and Linux
- uploading the zip to the Claude app, or adding it there from GitHub
- the Chrome side panel
- the menus in VS Code, JetBrains and the desktop app
- updating to a newer version from GitHub

Those steps follow the official documentation. If you try one, [tell us how it went](https://github.com/letsSchbang/from-zero/issues).

## Still stuck?

Write to Nikhil Mishra at [nikhil.mishra@schbang.com](mailto:nikhil.mishra@schbang.com), or [open an issue](https://github.com/letsSchbang/from-zero/issues). Say where you use Claude and what you saw. An issue is public, so leave out anything private.
