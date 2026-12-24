# Bespoke Bathroom UK · Social Studio

A local web app that runs the brand's social media content desk. It researches what is trending on Instagram, TikTok, YouTube, Facebook and Pinterest, then turns it into reels, carousels, statics and pins written for Bespoke Bathroom UK, with full scripts, captions, hashtags, lead mechanics and a PDF you can download.

## Install on Windows

1. Download **[Setup Social Studio.cmd](https://github.com/jawad150/social-studio/raw/main/Setup%20Social%20Studio.cmd)** and double-click it. If Windows warns about a downloaded file, choose **More info**, then **Run anyway**.
2. The setup installs Node.js if it is missing (Windows may ask for permission), downloads the studio into `%LOCALAPPDATA%\SocialStudio`, and asks how to sign in:
   - **1 Anthropic Console account** (recommended for teams): each person signs in with their own Console login and runs are billed per use to your organisation.
   - **2 Your own Claude plan** (Pro or Max): uses your plan's allowance. For your own computer only: Anthropic does not allow plan sign-in in tools shared with other people.
3. The studio opens. Press **Sign in**, open the sign-in page it links to, sign in, and paste the code back into the studio.
4. From then on, double-click the **Social Studio** icon on your desktop. It starts the studio in the background if needed and opens it in Chrome.

Instead of downloading the file, you can paste this into PowerShell:

```powershell
irm https://raw.githubusercontent.com/jawad150/social-studio/main/install.ps1 | iex
```

**Updates** install themselves: when you open the studio, it checks GitHub for a new version at most twice a day. Your briefs, planner, Brand Brain and settings are kept. Running the setup again does the same.

**Uninstall:** run `node launch.mjs --stop` in `%LOCALAPPDATA%\SocialStudio` (or restart the computer), then delete that folder and the desktop icon.

## Mac or Linux

1. Install Node.js (LTS) from nodejs.org.
2. Download this repository (green **Code** button, **Download ZIP**) and unzip it, or `git clone https://github.com/jawad150/social-studio.git`.
3. Mac: double-click `start.command`. Linux: run `./start.sh`. The studio opens at http://localhost:4321.
4. Press **Sign in** in the studio. Console sign-in on a Mac or Linux needs Anthropic's `ant` tool on the computer (`brew install anthropics/tap/ant` on a Mac); Claude plan sign-in needs nothing extra.

To have Claude Code set everything up for you instead, paste the prompt in [OPEN-WITH-CLAUDE.md](OPEN-WITH-CLAUDE.md).

## Host it on a subdomain

To run one shared studio on a server (for example `studio.yourdomain.co.uk`) that a team opens in the browser, with a password and an Anthropic API key, see [HOSTING.md](HOSTING.md). It includes a Dockerfile, a Render Blueprint and a prompt that has Claude Code deploy it for you.

## Signing in

The studio never stores an API key. Choose the sign-in in **Settings** (the gear icon), under **Sign in with**:

- **Anthropic Console:** signs in with Anthropic's `ant` tool, which the Windows setup installs. Each run's cost is shown live and saved with the brief.
- **Claude plan:** signs in Claude Code (which comes with the studio) to your Pro or Max plan. Briefs show "Claude plan" instead of a price, and runs count towards the plan's usage limits.

Press **Sign in** (or **Switch account**), open the link, sign in, and paste the code if the page shows one. If research ever says the sign-in has expired, press Sign in again.

## Every day

1. Open the studio. Today's research runs by itself the first time you open it each day.
2. Pick a focus: **Balanced**, **Lead Gen** (enquiries and 3D designs) or **Brand & Viral** (reach, shares, saves).
3. Set the **Target area** to the town, city or region you want leads from (for example Manchester or Surrey), or leave it empty for UK-wide. The research then looks for local moments, housing, searches and hashtags, gives at least half the ideas a local angle, and writes a ready-to-run local ad (headline, text, button, targeting, creative) for every lead-gen idea. The area is remembered.
4. Optional: type what you want in **Ask the studio**, in your own words (for example "lead ads for walk-in showers aimed at families"). The whole run is shaped around it. Press **Research this** (or Ctrl+Enter).
5. Switch platforms on or off. Switch on **Pinterest Lab** for static post and carousel ideas built from Pinterest trends.
6. Press **Research today** for a fresh run, or **Update · next 3 days** for a three-day plan. Both use the target area and anything typed in Ask the studio.
7. Tap any idea for the script, slides, caption, hashtags, local ad and Pinterest moodboards. Use **Rework** to change it.
8. **Add to planner** to move ideas through Planned, Scripted, Shot, Scheduled and Posted.
9. Press **Download PDF** for the brief, including the local signals and ads.

## Keep the agent sharp

- **Brand Brain:** fill in the [ADD] gaps (location, social handles, real reviews). Every research run reads it.
- **Learn from website and socials:** the agent reads the website and profiles and suggests updates for you to approve.
- **Strategy:** the plan the agent works inside. Download it as a PDF for the team.

## Good to know

- Everything is stored in the `data` folder of the studio on each computer. Briefs and the planner are not shared between computers.
- The studio keeps running in the background after you close the browser, so the next double-click opens it at once. If it does not open, the server's messages are in `data/server.log`.
- To open a particular Chrome profile, add a line such as `STUDIO_CHROME_PROFILE="Profile 4"` to a `.env` file in the studio folder (the profile's folder name is the last part of "Profile Path" on `chrome://version`).
- Settings lets you switch to Sonnet 5.5 for faster runs that use less, or Deep research for more searches.
- The studio only answers on this computer (http://localhost:4321); other devices on the network cannot open it.
