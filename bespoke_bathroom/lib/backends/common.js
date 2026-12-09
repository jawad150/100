// Helpers shared by both research backends.

export class EngineError extends Error {
  constructor(message, code) {
    super(message);
    this.code = code;
  }
}

export function hostOf(url) {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return url;
  }
}

// Replace dashes the brand never uses, everywhere in the output.
export function cleanText(value) {
  if (typeof value === "string")
    return value
      .replace(/\s+[—–]\s+/g, ", ")
      .replace(/[—]/g, ", ")
      .replace(/\s{2,}/g, " ")
      .trim();
  if (Array.isArray(value)) return value.map(cleanText);
  if (value && typeof value === "object") {
    const out = {};
    for (const [k, v] of Object.entries(value)) out[k] = cleanText(v);
    return out;
  }
  return value;
}

// billing "api": a dollar cost is tracked. billing "plan": runs use a Claude plan's allowance.
export function emptyUsage(billing) {
  return { billing, input: 0, output: 0, cacheWrite: 0, cacheRead: 0, searches: 0, fetches: 0, cost: billing === "api" ? 0 : null };
}
