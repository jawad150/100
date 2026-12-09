// Claude plan backend: runs Claude Code (through the Claude Agent SDK) on the Claude plan
// signed in on this computer, so runs use the plan's allowance and carry no dollar cost.
// For a person's own plan on their own computer only: Anthropic does not allow claude.ai
// plan sign-in in tools offered to other people.
import { query } from "@anthropic-ai/claude-agent-sdk";
import { z } from "zod";
import { EngineError, hostOf, cleanText } from "./common.js";
import { WORK_DIR, planEnv } from "../auth.js";

// Credential sources that mean the run is on the Claude plan. Anything else (an API key,
// an API-key helper) would bill API credits instead, so the backend refuses to run.
const PLAN_SOURCES = new Set(["none", "oauth", "/login managed key"]);

// Claude Code validates output schemas as JSON Schema draft-07, so write them in that dialect
// without a $schema line (zod's default draft 2020-12 is rejected).
function jsonSchema(schema) {
  const { $schema, ...rest } = z.toJSONSchema(schema, { target: "draft-7" });
  return rest;
}

function planError(text) {
  const t = String(text || "");
  if (/not logged in|please run \/login|invalid api key|authentication|oauth token|401/i.test(t))
    return new EngineError("Claude Code is not signed in to your Claude plan. Press Sign in in Settings, then retry.", "auth");
  if (/usage limit|rate limit|limit reached|429|overloaded/i.test(t))
    return new EngineError("Your Claude plan's usage limit has been reached for now. Wait for it to reset, then try again.", "rate_limit");
  return new EngineError(t || "Claude Code stopped unexpectedly. Try again.", "api");
}

export function createPlanBackend({ system }) {
  // One Claude Code turn. `web` turns on WebSearch and WebFetch; `schema` asks for
  // structured output. Returns the text or the validated object, and adds to `usage`.
  async function run({ model, effort, prompt, web = false, schema, maxTurns, onEvent = () => {}, signal, usage }) {
    if (signal?.aborted) throw new EngineError("Research cancelled.", "cancelled");
    const tools = web ? ["WebSearch", "WebFetch"] : [];
    const abortController = new AbortController();
    const onAbort = () => abortController.abort();
    signal?.addEventListener("abort", onAbort);
    let result = null;
    let wroteAnnounced = false;
    try {
      const q = query({
        prompt,
        options: {
          model,
          effort,
          systemPrompt: system(),
          tools,
          allowedTools: tools,
          permissionMode: "dontAsk",
          settingSources: [],
          strictMcpConfig: true,
          persistSession: false,
          cwd: WORK_DIR,
          env: planEnv(),
          maxTurns: maxTurns ?? (web ? 60 : 8),
          abortController,
          ...(schema ? { outputFormat: { type: "json_schema", schema: jsonSchema(schema) } } : {}),
        },
      });
      for await (const m of q) {
        if (m.type === "system" && m.subtype === "init") {
          if (!PLAN_SOURCES.has(m.apiKeySource)) {
            abortController.abort();
            throw new EngineError(`Claude Code is set to use API billing (${m.apiKeySource}), not your Claude plan. Press Sign in in Settings.`, "auth");
          }
        } else if (m.type === "assistant") {
          for (const b of m.message?.content ?? []) {
            if (b.type === "tool_use" && b.name === "WebSearch" && b.input?.query) {
              usage.searches++;
              onEvent({ kind: "search", query: b.input.query });
            } else if (b.type === "tool_use" && b.name === "WebFetch" && b.input?.url) {
              usage.fetches++;
              onEvent({ kind: "fetch", url: b.input.url, host: hostOf(b.input.url) });
            } else if (b.type === "text" && web && !wroteAnnounced && b.text?.length > 400) {
              wroteAnnounced = true;
              onEvent({ kind: "stage", stage: "dossier", text: "Writing the research dossier" });
            }
          }
        } else if (m.type === "result") {
          result = m;
        }
      }
    } catch (err) {
      if (err instanceof EngineError) throw err;
      if (signal?.aborted || err?.name === "AbortError") throw new EngineError("Research cancelled.", "cancelled");
      throw planError(err?.message);
    } finally {
      signal?.removeEventListener("abort", onAbort);
    }

    if (!result) throw new EngineError("Claude Code ended without an answer. Try again.", "empty");
    for (const mu of Object.values(result.modelUsage ?? {})) {
      usage.input += mu.inputTokens ?? 0;
      usage.output += mu.outputTokens ?? 0;
      usage.cacheWrite += mu.cacheCreationInputTokens ?? 0;
      usage.cacheRead += mu.cacheReadInputTokens ?? 0;
    }
    onEvent({ kind: "usage", usage: { ...usage } });
    if (result.subtype !== "success") {
      if (result.subtype === "error_max_turns") throw new EngineError("The research ran out of steps. Try again, or switch Research depth to Standard.", "max_turns");
      if (result.subtype === "error_max_structured_output_retries") throw new EngineError("The brief came back in an unexpected format. Try again.", "parse");
      throw planError((result.errors ?? []).join(" "));
    }
    if (result.is_error) throw planError(result.result);

    if (!schema) {
      const text = String(result.result ?? "").trim();
      if (!text) throw new EngineError("The research came back empty. Try again.", "empty");
      return text;
    }
    const parsed = schema.safeParse(result.structured_output);
    if (!parsed.success) throw new EngineError("The brief did not match the expected structure. Try again.", "schema");
    return cleanText(parsed.data);
  }

  return {
    billing: "plan",
    web: ({ maxSearches, maxFetches, ...opts }) => run({ ...opts, web: true, maxTurns: opts.maxTurns ?? (maxSearches ? maxSearches + (maxFetches ?? 0) + 25 : undefined) }),
    structured: ({ shared, prompt, ...opts }) => run({ ...opts, prompt: shared ? `${shared}\n\n${prompt}` : prompt }),
  };
}
