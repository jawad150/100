# Host the Social Studio on a subdomain

The studio normally runs on one computer (http://localhost:4321). It can also run on a server at an address such as `studio.yourdomain.co.uk`, so a team opens it in the browser with nothing to install.

## How a hosted studio differs

- **Password:** it asks for a password before anything loads (`STUDIO_PASSWORD`). It refuses to start without one.
- **Sign-in:** it uses an **Anthropic API key** set in the hosting dashboard (`ANTHROPIC_API_KEY`), from an Anthropic Console account (console.anthropic.com, API keys). Runs are billed per use to that Console organisation and each brief shows its cost. Claude plan (Pro or Max) sign-in is switched off: Anthropic does not allow it in tools shared with other people.
- **Data:** briefs, the planner, the Brand Brain and settings are kept on a persistent disk mounted at `/data`. On first start the disk is filled with the Brand Brain, strategy and briefs from the repository.
- **One studio for everyone:** everyone with the password shares the same briefs, planner and Brand Brain.

## What is in the repository

- `Dockerfile`: builds the hosted studio (Node 22, hosted mode on, data in `/data`).
- `render.yaml`: a Render Blueprint (a web service on the Starter plan with a 1 GB disk). Render asks for `STUDIO_PASSWORD` and `ANTHROPIC_API_KEY` when you create it; they are never stored in the repository.
- `/healthz`: answers "ok" without the password, for the host's health check.

Any host that runs a Docker image with a persistent disk works (Render, Railway, Fly.io, a VPS). Render is the simplest because of the Blueprint.

## Set it up with Claude Code

Open a new Claude Code session on the account whose GitHub (and hosting) you want to use, and paste this prompt:

```text
Deploy the Bespoke Bathroom UK Social Studio to a subdomain for testing.

1. The studio is the public GitHub repository jawad150/social-studio (branch main). Fork it into the GitHub account connected to this session (gh repo fork jawad150/social-studio --clone) so I own the copy I deploy, and work in that clone.
2. Before doing anything else, read README.md, HOSTING.md, Dockerfile, render.yaml, server.js (the hosted-mode part near the top) and .claude/agents/bespoke-bathroom-social.md.
3. Ask me two things, then wait: which host to use (recommend Render with the included render.yaml; Railway, Fly.io or a VPS also work) and the subdomain to use (for example studio.<my domain>), plus where my domain's DNS is managed.
4. Deploy from my fork. On Render: walk me through New, Blueprint, choosing my fork, so Render creates the web service and its 1 GB disk at /data. I sign in to the host myself. When it asks for STUDIO_PASSWORD (at least 8 characters) and ANTHROPIC_API_KEY (from my Anthropic Console account, API keys), I type them into the host's dashboard myself. Never ask me to paste a password or key into this chat, never put them in a file, and never commit them.
5. Add the subdomain as a custom domain in the host, then tell me the exact DNS record to add (usually a CNAME from the subdomain to the host's address) at my DNS provider, and wait until I say it is added. Then check that the subdomain loads over HTTPS.
6. Check it works: https://<subdomain>/healthz answers ok; the subdomain asks for the password; after I sign in, Settings says the studio runs on the server's Anthropic API key. Ask me before running a test research, because each run is billed to my Anthropic Console account.
7. Tell me the address, how to change the password (the STUDIO_PASSWORD environment variable, then redeploy), and that new versions deploy when I sync my fork with jawad150/social-studio.
8. Follow the writing rules in the agent file: British English, no em-dashes, never invent reviews or stats.
```

## Doing it by hand on Render

1. Fork `jawad150/social-studio` on GitHub.
2. On render.com: **New**, **Blueprint**, choose your fork. Enter `STUDIO_PASSWORD` and `ANTHROPIC_API_KEY` when asked.
3. When the service is live, open its **Settings**, **Custom Domains**, add your subdomain, and add the CNAME record Render shows at your DNS provider.
4. Open the subdomain, type any user name and the password.

To change the password or key later, edit the environment variables in the host's dashboard and redeploy.
