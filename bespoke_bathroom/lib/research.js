// The research engine. Phase 1 researches the live web; phase 2 turns the dossier into a
// structured, brand-trained brief. It runs on one of two sign-ins, chosen in Settings:
//   console: an Anthropic Console account (`ant auth login`), billed per use. For teams.
//   plan:    the Claude plan signed in to Claude Code on this computer. Personal use only.
import { BriefSchema, BriefPlanSchema, SingleIdeaSchema, BrandUpdateSchema, LocalAdsSchema } from "./schema.js";
import { buildSystemPrompt, researchTask, dossierBlock, planTask, ideaTask, localAdsTask, reworkTask, brandLearnTask, brandUpdateTask } from "./prompts.js";
import { EngineError, emptyUsage } from "./backends/common.js";
import { createConsoleBackend } from "./backends/console.js";
import { createPlanBackend } from "./backends/plan.js";
import { signInCommand } from "./auth.js";

export { EngineError };

export const MODELS = [
  { id: "claude-opus-5-5", label: "Opus 5.5 (best, default)" },
  { id: "claude-sonnet-5-5", label: "Sonnet 5.5 (faster, uses less)" },
];

const WEIGHTS = {
  balanced: { reach: 0.3, business: 0.3, brand_fit: 0.25, ease: 0.15 },
  leadgen: { reach: 0.2, business: 0.5, brand_fit: 0.2, ease: 0.1 },
  brand: { reach: 0.45, business: 0.1, brand_fit: 0.3, ease: 0.15 },
};

const clamp = (n) => Math.max(0, Math.min(100, Math.round(Number(n) || 0)));

export function scoreIdeas(brief, focus) {
  const w = WEIGHTS[focus] ?? WEIGHTS.balanced;
  for (const idea of brief.ideas) {
    const s = idea.scores;
    for (const k of ["reach", "business", "ease", "brand_fit"]) s[k] = clamp(s[k]);
    s.overall = clamp(s.reach * w.reach + s.business * w.business + s.brand_fit * w.brand_fit + s.ease * w.ease);
  }
  for (const t of brief.trends) t.brand_fit = clamp(t.brand_fit);
  brief.top_picks = [...brief.ideas]
    .sort((a, b) => b.scores.overall - a.scores.overall)
    .slice(0, 3)
    .map((i) => i.id);
  return brief;
}

// Run fn over items with at most `limit` in flight, keeping the input order.
async function mapLimit(items, limit, fn) {
  const out = new Array(items.length);
  let next = 0;
  const worker = async () => {
    while (next < items.length) {
      const i = next++;
      out[i] = await fn(items[i]);
    }
  };
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, worker));
  return out;
}

export class ResearchEngine {
  constructor({ getConfig, getBrand, getStrategy }) {
    this.getConfig = getConfig;
    this.getBrand = getBrand;
    this.getStrategy = getStrategy;
    const system = () => buildSystemPrompt(this.getBrand(), this.getStrategy());
    this.backends = {
      console: createConsoleBackend({ system, signInCommand: signInCommand("console") }),
      plan: createPlanBackend({ system }),
    };
  }

  settings() {
    const cfg = this.getConfig();
    const hosted = process.env.STUDIO_HOSTED === "1" || !["127.0.0.1", "localhost", "::1"].includes(process.env.HOST || "127.0.0.1");
    const backend = hosted ? this.backends.console : this.backends[cfg.authMode] ?? this.backends.console;
    return { model: cfg.model || "claude-opus-5-5", deep: cfg.depth === "deep", backend };
  }

  // location: the UK area to target ("" = UK-wide). request: the team's own words for this run.
  async runBrief({ kind, focus, sources, pinterest, today, location = "", request = "", onEvent, signal }) {
    const { model, deep, backend } = this.settings();
    const usage = emptyUsage(backend.billing);
    onEvent({ kind: "stage", stage: "research", text: kind === "forecast" ? "Scanning trends for the next three days" : "Scanning today's trends" });
    const dossier = await backend.web({
      model,
      effort: deep ? "high" : "medium",
      prompt: researchTask({ kind, focus, sources, pinterest, today, depth: deep ? "deep" : "standard", location, request }),
      maxSearches: deep ? 35 : 18,
      maxFetches: deep ? 15 : 8,
      onEvent,
      signal,
      usage,
    });

    // A list of full ideas is too large for one structured answer, so the brief is planned
    // first (with an outline per idea) and each idea is then written in full.
    onEvent({ kind: "stage", stage: "ideas", text: "Planning the brief from the research" });
    const ideaCount = kind === "forecast" ? 9 : deep ? 10 : 8;
    const shared = dossierBlock(dossier);
    const onUsage = (e) => e.kind === "usage" && onEvent(e);
    const plan = await backend.structured({
      model,
      effort: "high",
      shared,
      prompt: planTask({ kind, focus, pinterest, today, ideaCount, location, request }),
      schema: BriefPlanSchema,
      onEvent: onUsage,
      signal,
      usage,
    });
    if (!plan.idea_outlines.length) throw new EngineError("The plan came back with no ideas. Try again.", "empty");

    onEvent({ kind: "stage", stage: "ideas", text: `Writing ${plan.idea_outlines.length} ideas for the brand` });
    let written = 0;
    const writeIdea = async (outline) => {
      const data = await backend.structured({
        model,
        effort: "high",
        shared,
        prompt: ideaTask({ focus, plan, outline, location, request }),
        schema: SingleIdeaSchema,
        onEvent: onUsage,
        signal,
        usage,
      });
      // The outline decides identity and placement; the full idea fills in the rest.
      const idea = { ...data.idea, id: outline.id, day: outline.day, format: outline.format };
      onEvent({ kind: "progress", count: ++written });
      return idea;
    };
    // On the Console the first idea runs alone to warm the dossier cache; then 3 at a time.
    const [first, ...rest] = plan.idea_outlines;
    const ideas = backend.billing === "api" ? [await writeIdea(first), ...(await mapLimit(rest, 3, writeIdea))] : await mapLimit(plan.idea_outlines, 3, writeIdea);

    // With a target area, write a local ad for each lead-gen idea and attach it.
    const leadIdeas = ideas.filter((i) => i.goal === "lead_gen");
    if (location && leadIdeas.length) {
      onEvent({ kind: "stage", stage: "ideas", text: `Writing local ads for ${location}` });
      try {
        const { ads } = await backend.structured({ model, effort: "medium", shared, prompt: localAdsTask({ location, ideas: leadIdeas }), schema: LocalAdsSchema, onEvent: onUsage, signal, usage });
        for (const { idea_id, ...ad } of ads) {
          const idea = ideas.find((i) => i.id === idea_id);
          if (idea) idea.local_ad = ad;
        }
      } catch (err) {
        if (err.code === "cancelled") throw err;
        console.error(`  Local ads skipped (${err.code ?? "unknown"}): ${err.message}`);
      }
    }

    const { idea_outlines, ...frame } = plan;
    const parsed = BriefSchema.safeParse({ ...frame, ideas });
    if (!parsed.success) throw new EngineError("The brief did not match the expected structure. Try again.", "schema");
    const brief = parsed.data;
    scoreIdeas(brief, focus);
    return { brief, dossier, usage, model };
  }

  async rework({ idea, instruction, focus, location = "", signal }) {
    const { model, backend } = this.settings();
    const usage = emptyUsage(backend.billing);
    const { local_ad, ...current } = idea;
    const data = await backend.structured({ model, effort: "medium", prompt: reworkTask({ idea: current, instruction, focus, location }), schema: SingleIdeaSchema, signal, usage });
    return { idea: data.idea, usage };
  }

  async learnBrand({ website, handles, onEvent, signal }) {
    const { model, backend } = this.settings();
    const usage = emptyUsage(backend.billing);
    onEvent({ kind: "stage", stage: "research", text: "Reading the website and social profiles" });
    const report = await backend.web({ model, effort: "medium", prompt: brandLearnTask({ website, handles }), maxSearches: 10, maxFetches: 10, onEvent, signal, usage });
    onEvent({ kind: "stage", stage: "ideas", text: "Drafting Brand Brain updates" });
    const proposal = await backend.structured({ model, effort: "medium", prompt: brandUpdateTask(report), schema: BrandUpdateSchema, onEvent, signal, usage });
    return { proposal, report, usage };
  }
}
