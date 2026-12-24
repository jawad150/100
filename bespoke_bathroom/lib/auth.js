// Sign-in for the studio. Two modes, chosen in Settings (config.authMode):
//   console: an Anthropic Console account, signed in with Anthropic's `ant` tool. Billed per
//            use to the Console organisation. The supported choice for a studio used by a team.
//   plan:    the Claude plan (Pro, Max) signed in to Claude Code on this computer, through the
//            Claude Agent SDK. Uses the plan's allowance. For a person's own plan only.
// No API key is ever stored by the studio. The Sign in button runs the sign-in command,
// shows its link, and passes the code the person pastes back to it.
import os from "node:os";
import path from "node:path";
import fs from "node:fs";
import { execFile, spawn } from "node:child_process";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { loadConfigWithSource } from "@anthropic-ai/sdk/core/credentials";

const require = createRequire(import.meta.url);
const appDir = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const isWin = process.platform === "win32";

// Claude Code runs here: an empty folder, so no project files, settings or CLAUDE.md apply.
export const WORK_DIR = path.join(os.tmpdir(), "bespoke-bathroom-studio");
fs.mkdirSync(WORK_DIR, { recursive: true });

// The environment for Claude Code in plan mode: API keys, auth tokens and Console profiles
// are removed, so the only credential it can find is the Claude plan login.
export function planEnv() {
  const env = { ...process.env, CLAUDE_AGENT_SDK_CLIENT_APP: "bespoke-bathroom-social-studio/1.0" };
  for (const k of ["ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_PROFILE", "ANTHROPIC_BASE_URL"]) delete env[k];
  env.ANTHROPIC_CONFIG_DIR = path.join(WORK_DIR, "no-console-profile");
  return env;
}

// The Claude Code binary that ships with the Agent SDK for this platform.
function claudeBin() {
  try {
    const pkg = require.resolve(`@anthropic-ai/claude-agent-sdk-${process.platform}-${process.arch}/package.json`);
    const bin = path.join(path.dirname(pkg), isWin ? "claude.exe" : "claude");
    return fs.existsSync(bin) ? bin : null;
  } catch {
    return null;
  }
}

// Anthropic's `ant` tool: the copy the installer puts in bin/, or one on this computer.
function antBin() {
  const exe = isWin ? "ant.exe" : "ant";
  const candidates = [path.join(appDir, "bin", exe), path.join(os.homedir(), ".local", "bin", exe)];
  for (const dir of (process.env.PATH || "").split(path.delimiter)) if (dir) candidates.push(path.join(dir, exe));
  return candidates.find((p) => fs.existsSync(p)) ?? null;
}

export function signInCommand(mode) {
  if (mode === "plan") return isWin ? "claude.cmd auth login" : "claude auth login";
  return "ant auth login";
}

const cache = new Map();

async function checkConsole() {
  try {
    const loaded = await loadConfigWithSource();
    if (loaded) return { signedIn: true, account: loaded.fromFile ? "Anthropic Console" : "environment", plan: null };
  } catch {
    /* unreadable profile: signed out */
  }
  if (process.env.ANTHROPIC_AUTH_TOKEN || process.env.ANTHROPIC_API_KEY) return { signedIn: true, account: "environment", plan: null };
  return { signedIn: false, account: null, plan: null, missing: antBin() ? null : "ant" };
}

function checkPlan() {
  const bin = claudeBin();
  return new Promise((resolve) => {
    if (!bin) return resolve({ signedIn: false, account: null, plan: null, missing: "claude" });
    execFile(bin, ["auth", "status"], { env: planEnv(), cwd: WORK_DIR, timeout: 20000, windowsHide: true }, (err, stdout) => {
      try {
        const s = JSON.parse(stdout);
        const onPlan = s.loggedIn && s.authMethod && !/api.?key|console/i.test(s.authMethod);
        resolve({ signedIn: !!onPlan, account: onPlan ? s.email ?? "Claude plan" : null, plan: s.subscriptionType ?? null });
      } catch {
        resolve({ signedIn: false, account: null, plan: null });
      }
    });
  });
}

// Whether the given mode is signed in. Cached for 20 seconds unless `fresh`.
export async function authStatus(mode = "console", { fresh = false } = {}) {
  const hit = cache.get(mode);
  if (!fresh && hit && Date.now() - hit.at < 20000) return hit.value;
  const value = { mode, ...(mode === "plan" ? await checkPlan() : await checkConsole()) };
  cache.set(mode, { at: Date.now(), value });
  return value;
}

// ---------- In-app sign-in ----------
let session = null;

export function loginState() {
  if (!session) return { state: "idle" };
  const { mode, state, url, error } = session;
  return { mode, state, url, error };
}

export function startLogin(mode) {
  cancelLogin();
  const bin = mode === "plan" ? claudeBin() : antBin();
  if (!bin) {
    session = { mode, state: "failed", error: mode === "plan" ? "Claude Code is missing. Run the installer again." : "Anthropic's ant tool is missing. Run the installer again." };
    return loginState();
  }
  const args = mode === "plan" ? ["auth", "login", "--claudeai"] : ["auth", "login", "--no-browser"];
  const env = mode === "plan" ? planEnv() : { ...process.env };
  if (mode !== "plan") for (const k of ["ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"]) delete env[k];
  const child = spawn(bin, args, { cwd: WORK_DIR, env, stdio: ["pipe", "pipe", "pipe"], windowsHide: true });
  const s = { mode, child, state: "starting", url: null, error: null, out: "" };
  session = s;
  const onData = (d) => {
    s.out = (s.out + d.toString()).slice(-4000);
    if (!s.url) {
      const m = s.out.match(/https:\/\/\S+/);
      if (m) s.url = m[0];
    }
    if (/Code:\s*$|Paste code/i.test(s.out) && s.state === "starting") s.state = "waiting";
  };
  child.stdout.on("data", onData);
  child.stderr.on("data", onData);
  child.on("exit", (code) => {
    if (session !== s) return;
    cache.delete(mode);
    if (code === 0) s.state = "done";
    else if (s.state !== "cancelled") {
      s.state = "failed";
      const last = s.out.trim().split(/\r?\n/).filter(Boolean).pop() || "";
      s.error = /timed out/i.test(s.out)
        ? "The sign-in timed out. Press Sign in to try again."
        : /invalid_grant|invalid 'code'|invalid code/i.test(s.out)
          ? "That code did not work. A code works once and expires within minutes: press Sign in to get a new one."
          : last.replace(/^Code:\s*/, "") || "The sign-in did not finish. Try again.";
    }
  });
  return loginState();
}

export function submitCode(code) {
  if (!session?.child || session.state === "done") return loginState();
  session.child.stdin.write(`${String(code).trim()}\n`);
  session.state = "checking";
  return loginState();
}

export function cancelLogin() {
  if (session?.child && session.child.exitCode === null) {
    session.state = "cancelled";
    session.child.kill();
  }
  session = null;
}
