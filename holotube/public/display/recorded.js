import { buildMatcher, choose } from './match.js';
import { keep } from './ears/keep.js';

// The host with recorded answers only. It understands the guest on the device and plays the recording that fits,
// so nothing is sent to an AI service and a question costs nothing.
// open() returns something that looks like the WebSocket of the live host, so the rest of the page needs no second path.
const pick = (list) => list[Math.floor(Math.random() * list.length)];

export async function openRecorded({ answers, arabic, audio, onLoading }) {
  const items = new Map(answers.items.map((a) => [a.id, { ...a, ...(arabic === 'standard' && a.standard) }])); // not recorded in standard Arabic: the Qatari one
  const match = buildMatcher([...answers.items.filter((a) => a.q.length), { id: '', q: answers.offTopic }]);
  const off = new Set((answers.categories ?? []).filter((c) => !c.on).map((c) => c.id));
  const voices = new Map();
  let done = 0;
  const voicesReady = Promise.all([...items.values()].map(async (a) => {
    const sound = await audio.decodeAudioData(await (await keep(`/media/${a.file}`)).arrayBuffer());
    const x = sound.getChannelData(0), pcm = new Int16Array(x.length);
    for (let i = 0; i < x.length; i++) pcm[i] = Math.max(-1, Math.min(1, x[i])) * 32767;
    voices.set(a.id, pcm);
    onLoading(++done, answers.items.length);
  }));

  const ears = new Worker('/display/ears/worker.js', { type: 'module' });
  let line = null, last = {};
  // The first start downloads the speech model (about 90 MB); later starts take it from the device.
  await Promise.all([voicesReady, new Promise((ok, bad) => {
    ears.onerror = (e) => bad(new Error(`Speech recognition: ${e.message || 'could not start'}`));
    ears.onmessage = ({ data }) => (data.type === 'ready' ? ok() : bad(new Error(`Speech recognition: ${data.text}`)));
    ears.postMessage({ rate: audio.sampleRate });
  })]);
  ears.onerror = (e) => console.error('[ears]', e.message);
  ears.onmessage = ({ data }) => data.type === 'heard' && line?.heard(data);

  return {
    get last() { return last; },
    /** How strong a voice must be to be the guest's. */
    set loud(level) { ears.postMessage({ loud: level }); },
    /** `welcome` is false when the same people are still there: he listens without greeting them again. */
    open({ welcome = true, canHear = () => true } = {}) {
      let misses = 0;
      const tell = (m) => ws.readyState === 1 && ws.onmessage?.({ data: m instanceof ArrayBuffer ? m : JSON.stringify(m) });
      const say = (id) => {
        const { say: text, media } = items.get(id), pcm = voices.get(id);
        // The film of an answer plays while he speaks. What belongs to the last answer goes away.
        tell(media ? { type: 'showMedia', id: media, now: true, seconds: pcm.length / audio.sampleRate } : { type: 'hideMedia' });
        // Voice and caption go out in small steps, so the words appear while they are spoken.
        const words = text.split(' ');
        let from = 0, chars = 0;
        for (let i = 0; i < words.length; i += 3) {
          const part = words.slice(i, i + 3).join(' ') + ' ';
          chars += part.length;
          const to = i + 3 >= words.length ? pcm.length : Math.round((pcm.length * chars) / (text.length + 1));
          tell(pcm.slice(from, to).buffer);
          tell({ type: 'caption', text: part });
          from = to;
        }
        tell({ type: 'turnEnd' });
      };
      const ws = {
        readyState: 1,
        send(m) {
          if (m instanceof ArrayBuffer) return ears.postMessage({ pcm: m }, [m]);
          if (JSON.parse(m).type === 'micOff') ears.postMessage({ reset: true });
        },
        close() {
          ws.readyState = 3;
          if (line === ws) line = null;
          ears.postMessage({ reset: true });
        },
        heard({ text, ms, level }) {
          const best = choose(match(text), text);
          if (best.id && off.has(items.get(best.id)?.category)) best.id = '';
          last = { text, ms, level, answer: best.id ?? '-', score: best.s };
          if (!canHear()) { last.answer = '- (nobody near)'; return; }
          if (best.id === undefined) return; // a noise, or words between other people
          tell({ type: 'heard', text });
          if (best.id) { misses = 0; return say(best.id); }
          // Off the list. Once is enough: after that it is probably talk in the hall, and he waits for a question he knows.
          if (++misses <= 1) say(pick(answers.sorry));
        },
      };
      line = ws;
      setTimeout(() => { tell({ type: 'ready' }); if (welcome) say(pick(answers.welcome)); });
      return ws;
    },
  };
}
