# Open the Social Studio with Claude Code

On Windows the easiest way is the setup file in the [README](README.md). To have Claude Code do the set-up instead, paste the prompt below into Claude Code (the Code tab of the Claude desktop app, or `claude` in a terminal) on the computer you want to run the studio on.

---

```text
Set up and open the Bespoke Bathroom UK Social Studio on this computer.

1. The studio is the GitHub repository github.com/jawad150/social-studio (branch main). On Windows, install it with its own setup: run powershell -NoProfile -ExecutionPolicy Bypass -File install.ps1 from a clone, or "irm https://raw.githubusercontent.com/jawad150/social-studio/main/install.ps1 | iex" in a terminal tab I can see, because it asks me how to sign in. On a Mac or Linux, clone the repository, run npm install, and start node server.js in a terminal tab.
2. Before changing anything, read README.md, data/brand.json, data/strategy.json and .claude/agents/bespoke-bathroom-social.md in the studio folder (on Windows: %LOCALAPPDATA%\SocialStudio).
3. Open http://localhost:4321. Tell me to press Sign in in the studio, choose Anthropic Console (for a team, billed per use) or my own Claude plan (personal use only), open the sign-in link and paste the code back into the studio. Never enter a sign-in code or password for me.
4. Confirm Settings shows the account as signed in, and tell me that from now on I only need to double-click the Social Studio icon on the desktop (Windows) or start.command (Mac).
5. Follow the writing rules in the agent file: British English, no em-dashes, never invent reviews or stats.
```
