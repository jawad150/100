// Console backend: the Anthropic API, signed in with an Anthropic Console account through
// `ant auth login` (the SDK finds that login on its own; no key is stored by the studio).
// Billed per use to the Console organisation, so every run carries a dollar cost.
import Anthropic from "@anthropic-ai/sdk";
import { zodOutputFormat } from "@anthropic-ai/sdk/helpers/zod";
import { EngineError, hostOf, cleanText } from "./common.js";

const BETAS = ["server-side-fallback-2026-07-01"];
// $ per million tokens [input, output]; web search is $10 per 1,000 searches.
const PRICES = { "claude-opus-5-5": [4, 20], "claude-sonnet-5-5": [2, 10] };
const SEARCH_PRICE = 0.01;

function addUsage(total, usage, model) {
  if (!usage) return;
  const [pin, pout] = PRICES[model] ?? PRICES["claude-opus-5-5"];
  const input = usage.input_tokens ?? 0;
  const output = usage.output_tokens ?? 0;
  const cw = usage.cache_creation_input_tokens ?? 0;
  const cr = usage.cache_read_input_tokens ?? 0;
  const searches = usage.server_tool_use?.web_search_requests ?? 0;
  total.input += input;
  total.output += output;
  total.cacheWrite += cw;
  total.cacheRead += cr;
  total.searches += searches;
  total.fetches += usage.server_tool_use?.web_fetch_requests ?? 0;
  total.cost += (input * pin + cw * pin * 1.25 + cr * pin * 0.1 + output * pout) / 1e6 + searches * SEARCH_PRICE;
}

function translateError(err, signInCommand) {
  if (err instanceof EngineError) return err;
  if (err instanceof Anthropic.AuthenticationError || err instanceof Anthropic.PermissionDeniedError)
    return new EngineError(`Your Anthropic Console sign-in has expired or was refused. Press Sign in in Settings (or run ${signInCommand}), then retry.`, "auth");
  if (err instanceof Anthropic.RateLimitError) return new EngineError("Anthropic rate limit reached. Wait a minute and try again.", "rate_limit");
  if (err instanceof Anthropic.BadRequestError) return new EngineError(`The request was rejected: ${err.message}`, "bad_request");
  if (err instanceof Anthropic.APIConnectionError) return new EngineError("Could not reach Anthropic. Check your internet connection.", "network");
  if (err instanceof Anthropic.APIUserAbortError || err?.name === "AbortError") return new EngineError("Research cancelled.", "cancelled");
  if (err instanceof Anthropic.APIError) return new EngineError(`Anthropic API error ${err.status ?? ""}: ${err.message}`, "api");
  if (/credential|api key|apiKey|authentication/i.test(String(err?.message)))
    return new EngineError("Not signed in to an Anthropic Console account. Press Sign in in Settings, then retry.", "auth");
  return new EngineError(err?.message || String(err), "unknown");
}

export function createConsoleBackend({ system, signInCommand }) {
  const client = () => new Anthropic({ maxRetries: 3 });
  const systemBlock = () => [{ type: "text", text: system(), cache_control: { type: "ephemeral" } }];

  return {
    billing: "api",

    // A web-research turn with web search and web fetch, resumed across pause_turn.
    async web({ model, effort, prompt, maxSearches = 18, maxFetches = 8, onEvent = () => {}, signal, usage }) {
      try {
        const tools = [
          { type: "web_search_20260209", name: "web_search", max_uses: maxSearches, user_location: { type: "approximate", country: "GB", timezone: "Europe/London" } },
          { type: "web_fetch_20260209", name: "web_fetch", max_uses: maxFetches },
        ];
        const messages = [{ role: "user", content: prompt }];
        const texts = [];
        let wroteAnnounced = false;
        for (let turn = 0; turn < 6; turn++) {
          const stream = client().beta.messages.stream(
            { model, max_tokens: 32000, betas: BETAS, fallbacks: "default", system: systemBlock(), thinking: { type: "adaptive" }, output_config: { effort }, tools, messages },
            { signal }
          );
          const blocks = {};
          for await (const ev of stream) {
            if (ev.type === "content_block_start") {
              const b = ev.content_block;
              blocks[ev.index] = { type: b.type, name: b.name, input: b.input, json: "" };
              if (b.type === "web_search_tool_result" && Array.isArray(b.content)) {
                onEvent({ kind: "results", count: b.content.length, hosts: [...new Set(b.content.map((r) => hostOf(r.url)))].slice(0, 4) });
              } else if (b.type === "web_fetch_tool_result" && b.content?.url) {
                onEvent({ kind: "read", host: hostOf(b.content.url) });
              } else if (b.type === "text" && !wroteAnnounced) {
                wroteAnnounced = true;
                onEvent({ kind: "stage", stage: "dossier", text: "Writing the research dossier" });
              }
            } else if (ev.type === "content_block_delta" && ev.delta.type === "input_json_delta") {
              if (blocks[ev.index]) blocks[ev.index].json += ev.delta.partial_json;
            } else if (ev.type === "content_block_stop") {
              const b = blocks[ev.index];
              if (b?.type === "server_tool_use") {
                let input = b.input && Object.keys(b.input).length ? b.input : {};
                try {
                  if (b.json) input = JSON.parse(b.json);
                } catch {
                  /* partial input; skip the label */
                }
                if (b.name === "web_search" && input.query) onEvent({ kind: "search", query: input.query });
                else if (b.name === "web_fetch" && input.url) onEvent({ kind: "fetch", url: input.url, host: hostOf(input.url) });
              }
            }
          }
          const msg = await stream.finalMessage();
          addUsage(usage, msg.usage, model);
          onEvent({ kind: "usage", usage: { ...usage } });
          for (const block of msg.content) if (block.type === "text") texts.push(block.text);
          if (msg.stop_reason === "pause_turn") {
            messages.push({ role: "assistant", content: msg.content });
            onEvent({ kind: "stage", stage: "research", text: "Still researching, going deeper" });
            continue;
          }
          if (msg.stop_reason === "refusal") throw new EngineError("The model declined this research request. Try a different focus.", "refusal");
          break;
        }
        const text = texts.join("\n").trim();
        if (!text) throw new EngineError("The research came back empty. Try again.", "empty");
        return text;
      } catch (err) {
        throw translateError(err, signInCommand);
      }
    },

    // Structured output, streamed so long answers never time out. `shared` (the dossier) is
    // sent as its own cached block so the plan and every idea call reuse it.
    async structured({ model, effort, shared, prompt, schema, onEvent = () => {}, signal, usage }) {
      try {
        const content = shared
          ? [
              { type: "text", text: shared, cache_control: { type: "ephemeral" } },
              { type: "text", text: prompt },
            ]
          : prompt;
        const stream = client().beta.messages.stream(
          {
            model,
            max_tokens: 32000,
            betas: BETAS,
            fallbacks: "default",
            system: systemBlock(),
            thinking: { type: "adaptive" },
            output_config: { effort, format: zodOutputFormat(schema) },
            messages: [{ role: "user", content }],
          },
          { signal }
        );
        const msg = await stream.finalMessage();
        addUsage(usage, msg.usage, model);
        onEvent({ kind: "usage", usage: { ...usage } });
        if (msg.stop_reason === "refusal") throw new EngineError("The model declined to write this brief. Try a different focus.", "refusal");
        if (msg.stop_reason === "max_tokens") throw new EngineError("The answer was too long and got cut off. Try again.", "max_tokens");
        let data;
        try {
          data = JSON.parse(msg.content.filter((b) => b.type === "text").map((b) => b.text).join(""));
        } catch {
          throw new EngineError("The brief came back in an unexpected format. Try again.", "parse");
        }
        const parsed = schema.safeParse(data);
        if (!parsed.success) throw new EngineError("The brief did not match the expected structure. Try again.", "schema");
        return cleanText(parsed.data);
      } catch (err) {
        throw translateError(err, signInCommand);
      }
    },
  };
}
