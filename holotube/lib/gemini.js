import { buildPrompt, buildTools } from './prompt.js';

const BASE = process.env.GEMINI_BASE_URL || 'https://generativelanguage.googleapis.com/v1beta';

async function generate(apiKey, model, body) {
  const r = await fetch(`${BASE}/models/${model}:generateContent`, {
    method: 'POST',
    headers: { 'content-type': 'application/json', 'x-goog-api-key': apiKey },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(120_000),
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error?.message || `Gemini answered ${r.status}`);
  return j.candidates?.[0]?.content?.parts ?? [];
}

/** Text rehearsal with the same instructions the hologram uses. */
export async function rehearse({ apiKey, model, config, history }) {
  const contents = history.map((h) => ({ role: h.role === 'host' ? 'model' : 'user', parts: [{ text: h.text }] }));
  const tools = buildTools(config);
  const parts = await generate(apiKey, model, {
    systemInstruction: { parts: [{ text: buildPrompt(config) }] },
    contents,
    ...(tools.length && { tools }),
  });
  return {
    text: parts.filter((p) => p.text && !p.thought).map((p) => p.text).join('').trim(),
    shows: parts.filter((p) => p.functionCall?.name === 'show_media').map((p) => p.functionCall.args?.id),
  };
}

/** Reads a brochure (PDF or image) into plain text the admin can check and edit. */
export async function readBrochure({ apiKey, model, mimeType, data }) {
  const parts = await generate(apiKey, model, {
    contents: [{
      role: 'user',
      parts: [
        { inlineData: { mimeType, data: data.toString('base64') } },
        { text: 'Extract every fact in this document about companies, products, specifications, prices and contacts as clean plain text with short headings. Keep the original language and exact numbers. Add nothing that is not in the document, and no introduction.' },
      ],
    }],
  });
  return parts.filter((p) => p.text && !p.thought).map((p) => p.text).join('').trim();
}
