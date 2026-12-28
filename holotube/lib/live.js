import WebSocket from 'ws';
import { HttpsProxyAgent } from 'https-proxy-agent';
import { buildPrompt, buildTools } from './prompt.js';

const LIVE_URL = 'wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent';
const MAX_RECONNECTS = 5;

export function buildSetup(config, model, handle) {
  return {
    setup: {
      model: `models/${model}`,
      generationConfig: {
        responseModalities: ['AUDIO'],
        speechConfig: { voiceConfig: { prebuiltVoiceConfig: { voiceName: config.host.voice } } },
      },
      systemInstruction: { parts: [{ text: buildPrompt(config) }] },
      tools: buildTools(config),
      inputAudioTranscription: {},
      outputAudioTranscription: {},
      realtimeInputConfig: {
        activityHandling: config.display.allowInterrupt ? 'START_OF_ACTIVITY_INTERRUPTS' : 'NO_INTERRUPTION',
      },
      // Lets a conversation outlive Google's per-connection time limit.
      contextWindowCompression: { slidingWindow: {} },
      sessionResumption: handle ? { handle } : {},
    },
  };
}

/**
 * Bridges one tube to one Gemini Live conversation.
 * Tube -> server: binary = 16-bit mono PCM microphone audio, text = JSON {type}.
 * Server -> tube: binary = 24 kHz 16-bit PCM voice, text = JSON {type, ...}.
 */
export function bridge(tube, { config, apiKey, model, sampleRate, url = LIVE_URL, log = console }) {
  let upstream, handle, ready = false, greeted = false, done = false, retries = 0;
  const media = new Map(config.media.map((m) => [m.id, m]));

  const tell = (msg) => tube.readyState === WebSocket.OPEN && tube.send(JSON.stringify(msg));
  const send = (msg) => ready && upstream.readyState === WebSocket.OPEN && upstream.send(JSON.stringify(msg));
  const direct = (text) => send({ realtimeInput: { text: `[${text}]` } });

  const limit = setTimeout(() => finish('time-limit'), config.display.maxMinutes * 60_000);

  function finish(reason) {
    if (done) return;
    done = true;
    clearTimeout(limit);
    tell({ type: 'end', reason });
    tube.close();
    upstream?.close();
  }

  function runTool(call) {
    if (call.name === 'hide_media') {
      tell({ type: 'hideMedia' });
      return 'hidden';
    }
    const item = call.name === 'show_media' && media.get(call.args?.id);
    if (!item) return 'error: unknown media id';
    tell({ type: 'showMedia', id: item.id });
    return 'now showing';
  }

  function connect() {
    ready = false;
    const proxy = process.env.HTTPS_PROXY && url.startsWith('wss:') ? new HttpsProxyAgent(process.env.HTTPS_PROXY) : undefined;
    const ws = (upstream = new WebSocket(url, { headers: { 'x-goog-api-key': apiKey }, agent: proxy, handshakeTimeout: 10_000 }));

    ws.on('open', () => ws.send(JSON.stringify(buildSetup(config, model, handle))));

    ws.on('message', (raw) => {
      if (ws !== upstream || done) return;
      const m = JSON.parse(raw);
      if (m.setupComplete) {
        ready = true;
        tell({ type: 'ready' });
        if (!greeted) {
          greeted = true;
          direct(`A guest has just walked up to you. ${config.host.greeting} Speak ${config.host.languages.split(',')[0].trim()}, unless told otherwise here. Keep it to two short sentences.`);
        }
      }
      if (m.sessionResumptionUpdate?.resumable) handle = m.sessionResumptionUpdate.newHandle;
      if (m.toolCall) {
        const functionResponses = m.toolCall.functionCalls.map((f) => ({
          id: f.id,
          name: f.name,
          response: { result: runTool(f) },
          scheduling: 'SILENT', // the introduction was already spoken; do not talk over the video
        }));
        send({ toolResponse: { functionResponses } });
      }
      const c = m.serverContent;
      if (c) {
        if (c.interrupted) tell({ type: 'interrupted' });
        for (const p of c.modelTurn?.parts ?? []) {
          if (p.inlineData?.mimeType?.startsWith('audio/')) {
            retries = 0;
            tube.send(Buffer.from(p.inlineData.data, 'base64'));
          }
        }
        if (c.outputTranscription?.text) tell({ type: 'caption', text: c.outputTranscription.text });
        if (c.inputTranscription?.text) tell({ type: 'heard', text: c.inputTranscription.text });
        if (c.generationComplete || c.turnComplete) tell({ type: 'turnEnd' });
      }
      if (m.goAway) reconnect(ws);
    });

    ws.on('error', (e) => log.error('[live]', e.message));
    ws.on('close', (code, reason) => {
      if (ws !== upstream || done) return;
      if (code !== 1000) log.error('[live] closed', code, String(reason));
      reconnect(ws);
    });
  }

  function reconnect(old) {
    if (done || old !== upstream) return;
    if (++retries > MAX_RECONNECTS) return finish('unavailable');
    ready = false;
    upstream = null;
    old.close();
    setTimeout(() => !done && connect(), retries === 1 ? 0 : 1000 * retries);
  }

  tube.on('message', (data, isBinary) => {
    if (isBinary) {
      send({ realtimeInput: { audio: { data: data.toString('base64'), mimeType: `audio/pcm;rate=${sampleRate}` } } });
      return;
    }
    let msg;
    try { msg = JSON.parse(data); } catch { return; }
    if (msg.type === 'micOff') send({ realtimeInput: { audioStreamEnd: true } });
    if (msg.type === 'mediaEnded') direct('The video has finished. In one short sentence, ask the guest if they have a question about it.');
  });
  tube.on('close', () => finish('left'));
  tube.on('error', () => finish('error'));
  connect();
}
