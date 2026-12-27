// Stand-in for the Gemini Live service: speaks the documented message format.
import { WebSocketServer } from 'ws';

export function mockLive({ pcm = Buffer.alloc(48000), onMessage = () => {}, reply } = {}) {
  const wss = new WebSocketServer({ port: 0 });
  wss.on('connection', (ws, req) => {
    const send = (m) => ws.send(JSON.stringify(m));
    ws.speak = (text, tool) => {
      for (let i = 0; i < pcm.length; i += 9600) {
        send({ serverContent: { modelTurn: { parts: [{ inlineData: { mimeType: 'audio/pcm;rate=24000', data: pcm.subarray(i, i + 9600).toString('base64') } }] } } });
      }
      for (const w of text.split(/(?<= )/)) send({ serverContent: { outputTranscription: { text: w } } });
      if (tool) send({ toolCall: { functionCalls: [{ id: 'c1', ...tool }] } });
      send({ serverContent: { generationComplete: true } });
      send({ serverContent: { turnComplete: true } });
    };
    ws.on('message', (raw) => {
      const m = JSON.parse(raw);
      onMessage(m, ws, req);
      if (m.setup) {
        send({ setupComplete: {} });
        send({ sessionResumptionUpdate: { newHandle: 'h1', resumable: true } });
      }
      if (m.realtimeInput?.text) (reply ?? ((_t, w) => w.speak('Hello and welcome to our stand!')))(m.realtimeInput.text, ws);
    });
  });
  return { wss, url: `ws://127.0.0.1:${wss.address().port}`, close: () => { wss.clients.forEach((c) => c.terminate()); wss.close(); } };
}
