import { openVoice } from './voice.js';

// The host as a living circle of light instead of a person: a net of fine lines and points that breathes while it waits,
// ripples when a guest speaks and moves with every word it says itself.
const ROWS = 84, COLS = 168, DUST = 900, WIDTH = 1080, HEIGHT = 1920;

const VERTEX = `
attribute vec3 at;            // around, up, distance from the net
uniform float time, voice, guest, size;
uniform bool dots;
varying vec4 colour;
uniform bool dark;
void main() {
  float a = at.x + time * .07, b = at.y;
  vec3 n = vec3(cos(b) * cos(a), sin(b), cos(b) * sin(a));
  float calm = sin(n.x * 3.1 + time * .7) * sin(n.y * 2.7 - time * .55) + .6 * sin(n.z * 4.3 + n.x * 2. + time * .9) + .55 * sin(n.x * 7.3 - n.y * 4.1 + time * 1.1) * sin(n.z * 5.9 + time * .8);
  float talk = sin(n.y * 9. - time * 7.) * .5 + sin(n.x * 7. + n.z * 5. + time * 8.) * .5 + sin(n.z * 13. - time * 11.) * .3;
  float ripple = sin(acos(clamp(n.z, -1., 1.)) * 9. - time * 5.);
  float r = 1. + .062 * calm + .2 * voice * talk + .07 * guest * ripple + at.z * (1. + .5 * voice + .12 * sin(time * .8 + at.x * 9.));
  float tilt = .35 + .12 * sin(time * .21), c = cos(tilt), s = sin(tilt);
  vec3 p = n * r;
  p = vec3(p.x, p.y * c - p.z * s, p.y * s + p.z * c);
  float depth = 1. / (1. + .16 * p.z);
  vec2 q = p.xy * depth * .375 * (1. + .05 * voice);
  gl_Position = vec4(q.x * 2., q.y * 2. * ${(WIDTH / HEIGHT).toFixed(5)} + .24, 0., 1.);
  float rim = smoothstep(.35, 1.02, length(p.xy));            // the edge of the ball shines, its middle stays clear
  float way = .5 + .5 * sin(atan(p.y, p.x) + 2.4 + time * .16);
  vec3 blue = vec3(.05, .42, 1.), violet = vec3(.46, .14, .96), pink = vec3(1., .1, .53);
  vec3 tone = way < .5 ? mix(blue, violet, way * 2.) : mix(violet, pink, way * 2. - 1.);
  float strong = at.z > 0. ? .75 * (1. - at.z * 1.4) : (dots ? .28 + .72 * rim : .07 + .34 * rim);
  strong *= .8 + .35 * voice + .2 * guest;
  if (dark) tone = mix(tone, vec3(1.), .18);
  colour = vec4(tone, clamp(strong, 0., 1.));
  gl_PointSize = size * (at.z > 0. ? 1.5 : .8 + .9 * rim) * depth;
}`;
const FRAGMENT = `
precision mediump float;
varying vec4 colour;
uniform bool dots, dark;
void main() {
  float a = colour.a * (dots ? smoothstep(.5, .25, length(gl_PointCoord - .5)) : 1.);
  gl_FragColor = vec4(colour.rgb * a, dark ? 0. : a);
}`;

export async function openOrb({ canvas, audio, sampleRate, onVoiceEnd, background }) {
  canvas.width = WIDTH;
  canvas.height = HEIGHT;
  const gl = canvas.getContext('webgl', { alpha: true, antialias: true, premultipliedAlpha: true });
  if (!gl) throw new Error('This screen cannot draw the circle. Choose Hamad in the admin page.');
  const program = gl.createProgram();
  for (const [type, text] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
    const s = gl.createShader(type);
    gl.shaderSource(s, text);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    gl.attachShader(program, s);
  }
  gl.linkProgram(program);
  gl.useProgram(program);
  const set = Object.fromEntries(['time', 'voice', 'guest', 'size', 'dots', 'dark'].map((n) => [n, gl.getUniformLocation(program, n)]));

  const points = [], lines = [];
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    points.push((c / COLS) * 2 * Math.PI, ((r + 0.5) / ROWS - 0.5) * Math.PI, 0);
    const i = r * COLS + c;
    if (r % 2 === 0) lines.push(i, r * COLS + ((c + 1) % COLS));
    if (c % 2 === 0 && r + 1 < ROWS) lines.push(i, i + COLS);
  }
  for (let i = 0; i < DUST; i++) points.push(Math.random() * 2 * Math.PI, Math.asin(Math.random() * 2 - 1), 0.03 + 0.4 * Math.random() ** 2.5);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(points), gl.STATIC_DRAW);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(lines), gl.STATIC_DRAW);
  const at = gl.getAttribLocation(program, 'at');
  gl.enableVertexAttribArray(at);
  gl.vertexAttribPointer(at, 3, gl.FLOAT, false, 0, 0);
  gl.enable(gl.BLEND);
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  const [red, green, blue] = [1, 3, 5].map((i) => parseInt(background.slice(i, i + 2), 16));
  const dark = red * 0.3 + green * 0.6 + blue * 0.1 < 110;
  gl.uniform1i(set.dark, dark ? 1 : 0);

  const voice = openVoice({ audio, sampleRate, onVoiceEnd });
  const meter = new AnalyserNode(audio, { fftSize: 1024 }), wave = new Float32Array(1024);
  voice.out.connect(meter);
  voice.out.connect(audio.destination);

  let loud = 0, guest = 0, guestNow = 0, time = 0, last = performance.now();
  (function draw(now) {
    const ms = Math.min(100, now - last), near = (tau) => 1 - Math.exp(-ms / tau);
    last = now;
    voice.check(now);
    meter.getFloatTimeDomainData(wave);
    const level = voice.sounding ? Math.min(1, Math.sqrt(wave.reduce((s, v) => s + v * v, 0) / wave.length) * 5) : 0;
    loud += (level - loud) * near(level > loud ? 45 : 160);
    guest += (guestNow - guest) * near(90);
    time += (ms / 1000) * (1 + loud * 0.6);
    gl.uniform1f(set.time, time);
    gl.uniform1f(set.voice, loud);
    gl.uniform1f(set.guest, guest);
    gl.uniform1f(set.size, 4.2);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform1i(set.dots, 0);
    gl.drawElements(gl.LINES, lines.length, gl.UNSIGNED_SHORT, 0);
    gl.uniform1i(set.dots, 1);
    gl.drawArrays(gl.POINTS, 0, points.length / 3);
    requestAnimationFrame(draw);
  })(last);
  // A lost picture comes back only with a new page.
  canvas.addEventListener('webglcontextlost', () => location.reload());

  return {
    dark,
    get speaking() { return voice.speaking; },
    get clip() { return 'orb'; },
    get level() { return loud; },
    say: voice.say, endOfTurn: voice.endOfTurn, stop: voice.stop,
    greet() {},
    /** How loud the guest is, from 0 to 1. */
    hear(level) { guestNow = level; },
  };
}
