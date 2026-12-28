import { buildMatcher, choose } from './match.js';
import { keep } from './ears/keep.js';

// The host with recorded answers only. It understands the guest on the device and plays the recording that fits,
// so nothing is sent to an AI service and a question costs nothing.
// open() returns something that looks like the WebSocket of the live host, so the rest of the page needs no second path.
const pick = (list) => list[Math.floor(Math.random() * list.length)];

export async function openRecorded({ answers, audio, onLoading }) {
  const items = new Map(answers.items.map((a) => [a.id, a]));
  const match = buildMatcher([...answers.items.filter((a) => a.q.length), { id: '', q: answers.offTopic }]);
  const voices = new Map();
  let done = 0;
  const voicesReady = Promise.all(answers.items.map(async (a) => {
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
    open() {
      let misses = 0;
      const tell = (m) => ws.readyState === 1 && ws.onmessage?.({ data: m instanceof ArrayBuffer ? m : JSON.stringify(m) });
      const say = (id) => {
        const { say: text, media } = items.get(id), pcm = voices.get(id);
        if (!media) tell({ type: 'hideMedia' }); // the picture of the last answer does not fit this one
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
        if (media) tell({ type: 'showMedia', id: media }); // appears when the sentence has been spoken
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
        heard({ text, ms }) {
          const best = choose(match(text), text);
          last = { text, ms, answer: best.id ?? '-', score: best.s };
          if (best.id === undefined) return; // a noise, or words between other people
          tell({ type: 'heard', text });
          if (best.id) { misses = 0; return say(best.id); }
          // Off the list. Twice is enough: after that it is probably talk in the hall, and he waits for a question he knows.
          if (++misses <= 2) say(pick(answers.sorry));
        },
      };
      line = ws;
      setTimeout(() => { tell({ type: 'ready' }); say(pick(answers.welcome)); });
      return ws;
    },
  };
}
