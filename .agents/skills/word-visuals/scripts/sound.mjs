// Synthesised sound effects, mixed into one mono 48 kHz WAV. No samples, no licences.
import { writeFileSync } from "node:fs";

const RATE = 48000;
const TAU = Math.PI * 2;

export function writeSound(path, duration, events) {
  const mix = new Float32Array(Math.ceil(duration * RATE));
  let seed = 1;
  const noise = () => {
    seed = (seed * 16807) % 2147483647;
    return (seed / 2147483647) * 2 - 1;
  };
  const add = (at, length, fn) => {
    const from = Math.max(0, Math.round(at * RATE));
    const n = Math.round(length * RATE);
    for (let i = 0; i < n && from + i < mix.length; i++) mix[from + i] += fn(i / RATE, i / n);
  };
  // Noise through a resonant filter whose centre glides from f1 to f2.
  const swish = (at, length, f1, f2, gain, shape) => {
    let low = 0;
    let band = 0;
    add(at, length, (t, u) => {
      const k = 2 * Math.sin((Math.PI * (f1 + (f2 - f1) * u)) / RATE);
      low += k * band;
      band += k * (noise() - low - 0.6 * band);
      return band * gain * shape(u);
    });
  };
  const bell = (u) => Math.sin(Math.PI * u) ** 2;
  const ring = (at, freqs, length, gain) =>
    add(
      at,
      length,
      (t) =>
        freqs.reduce((a, f, i) => a + Math.sin(TAU * f * t) * Math.exp(-t * (5 + i * 3)), 0) *
        (gain / freqs.length),
    );
  const thud = (at, gain) =>
    add(
      at,
      0.45,
      (t) => Math.sin(TAU * (48 * t + 5 * (1 - Math.exp(-t * 22)))) * Math.exp(-t * 9) * gain,
    );
  const click = (at, gain, f = 2100) => {
    add(at, 0.03, (t) => (Math.sin(TAU * f * t) * 0.6 + noise() * 0.4) * Math.exp(-t * 190) * gain);
  };

  const sounds = {
    sign(t) {
      swish(t - 0.12, 0.6, 300, 2400, 0.16, bell);
      thud(t + 0.42, 0.3);
      ring(t + 0.42, [410, 1130, 2210], 0.6, 0.07);
    },
    crash(t) {
      swish(t - 0.1, 0.8, 250, 1800, 0.14, bell);
      thud(t + 0.7, 0.5);
      swish(t + 0.7, 0.7, 3200, 500, 0.4, (u) => (1 - u) ** 3);
      ring(t + 0.7, [523, 1370, 2890, 3910], 0.9, 0.12);
    },
    barrier(t, d) {
      swish(t - 0.12, 0.5, 200, 1500, 0.16, bell);
      thud(t + 0.4, 0.5);
      for (let i = 0; i * 0.7 < d - 0.8; i++)
        add(
          t + 0.7 + i * 0.7,
          0.16,
          (x, u) => Math.sin(TAU * 880 * x) * 0.05 * Math.min(1, u * 12, (1 - u) * 6),
        );
    },
    light(t, d) {
      swish(t - 0.1, 0.6, 300, 2000, 0.13, bell);
      for (const at of [0.35, d * 0.42, d * 0.62]) {
        click(t + at, 0.35, 900);
        thud(t + at, 0.14);
      }
    },
    neon(t, d) {
      for (const at of [0.06, 0.2, 0.31]) click(t + at, 0.22, 3400);
      add(
        t + 0.06,
        d - 0.1,
        (x, u) => Math.sign(Math.sin(TAU * 100 * x)) * 0.008 * Math.min(1, (1 - u) * 8),
      );
    },
    clock(t, d) {
      for (let i = 1; i < Math.round(d); i++) {
        const near = i / d;
        click(t + i, 0.3 + 0.3 * near, i % 2 ? 1900 : 1450);
        if (near > 0.5) thud(t + i, 0.32 * near);
      }
      add(
        t,
        d,
        (x, u) =>
          (Math.sin(TAU * 55 * x) + 0.6 * Math.sin(TAU * 58.3 * x)) *
          0.055 *
          u *
          Math.min(1, (1 - u) * 14),
      );
    },
    drive(t, d) {
      let low = 0;
      add(t, d, (x, u) => {
        low += 0.018 * (noise() - low);
        return low * 0.38 * Math.min(1, x * 3, (d - x) * 4) * (0.85 + 0.15 * Math.sin(u * 20));
      });
    },
  };
  for (const e of events) sounds[e.name]?.(e.start, e.duration);

  const data = Buffer.alloc(44 + mix.length * 2);
  data.write("RIFF", 0);
  data.writeUInt32LE(36 + mix.length * 2, 4);
  data.write("WAVEfmt ", 8);
  data.writeUInt32LE(16, 16);
  data.writeUInt16LE(1, 20);
  data.writeUInt16LE(1, 22);
  data.writeUInt32LE(RATE, 24);
  data.writeUInt32LE(RATE * 2, 28);
  data.writeUInt16LE(2, 32);
  data.writeUInt16LE(16, 34);
  data.write("data", 36);
  data.writeUInt32LE(mix.length * 2, 40);
  mix.forEach((v, i) => data.writeInt16LE(Math.round(Math.tanh(v) * 32767), 44 + i * 2));
  writeFileSync(path, data);
}
