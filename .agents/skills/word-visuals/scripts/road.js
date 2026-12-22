// Night drive on a canvas. draw(seconds) is a pure function of time, so every render is identical.
window.nightRoad = (canvas, { speed }) => {
  const W = (canvas.width = window.WV.width);
  const H = (canvas.height = window.WV.height);
  const g = canvas.getContext("2d");
  const hy = H * window.WV.horizon;
  const f = Math.max(W, H * 0.62) * 0.8;
  const camera = 1.5;
  const px = (x, z) => W / 2 + (f * x) / z;
  const py = (y, z) => hy + (f * (camera - y)) / z;
  const rand = (n) => {
    const v = Math.sin(n * 127.1 + 11.7) * 43758.5453;
    return v - Math.floor(v);
  };
  const quad = (x1, x2, z1, z2, fill) => {
    g.fillStyle = fill;
    g.beginPath();
    g.moveTo(px(x1, z1), py(0, z1));
    g.lineTo(px(x2, z1), py(0, z1));
    g.lineTo(px(x2, z2), py(0, z2));
    g.lineTo(px(x1, z2), py(0, z2));
    g.fill();
  };
  const glow = (x, y, r, color, alpha) => {
    const p = g.createRadialGradient(x, y, 0, x, y, r);
    p.addColorStop(0, `rgba(${color},${alpha})`);
    p.addColorStop(0.35, `rgba(${color},${alpha * 0.3})`);
    p.addColorStop(1, `rgba(${color},0)`);
    g.fillStyle = p;
    g.fillRect(x - r, y - r, r * 2, r * 2);
  };
  const ridge = (base, height, seed, fill) => {
    g.fillStyle = fill;
    g.beginPath();
    g.moveTo(0, hy + 2);
    for (let x = 0; x <= W; x += 6) {
      const u = (x / W) * 6 + seed;
      g.lineTo(
        x,
        hy -
          base -
          height * (0.5 + 0.28 * Math.sin(u) + 0.16 * Math.sin(u * 2.7) + 0.06 * Math.sin(u * 9.1)),
      );
    }
    g.lineTo(W, hy + 2);
    g.fill();
  };

  return (s) => {
    const dist = s * speed;
    const sky = g.createLinearGradient(0, 0, 0, hy);
    sky.addColorStop(0, "#03050b");
    sky.addColorStop(0.6, "#0e1626");
    sky.addColorStop(1, "#33435c");
    g.fillStyle = sky;
    g.fillRect(0, 0, W, hy + 2);
    for (let i = 0; i < 150; i++) {
      const twinkle = 0.55 + 0.45 * Math.sin(s * (1 + rand(i + 900) * 3) + i);
      g.fillStyle = `rgba(214,226,255,${(0.15 + 0.6 * rand(i + 300)) * twinkle})`;
      const r = 0.6 + rand(i + 600) * 1.5;
      g.fillRect(rand(i) * W, rand(i + 150) ** 1.4 * hy * 0.85, r, r);
    }
    glow(W / 2, hy, W * 0.6, "255,170,92", 0.42);
    ridge(H * 0.03, H * 0.11, 1.3, "#1a263b");
    ridge(0, H * 0.075, 4.1, "#0c131f");

    const ground = g.createLinearGradient(0, hy, 0, H);
    ground.addColorStop(0, "#1b222c");
    ground.addColorStop(0.3, "#0b0e12");
    ground.addColorStop(1, "#050607");
    g.fillStyle = ground;
    g.fillRect(0, hy, W, H - hy);

    const tar = g.createLinearGradient(0, hy, 0, H);
    tar.addColorStop(0, "#4a4b4e");
    tar.addColorStop(0.2, "#303236");
    tar.addColorStop(1, "#191b1f");
    quad(-4.2, 4.2, 400, 0.9, tar);
    // Patches of coarser tar give the ground its speed.
    for (let i = 0; i < 46; i++) {
      const z = 60 - ((dist + rand(i + 40) * 60) % 60) + 0.9;
      const x = (rand(i + 80) - 0.5) * 7.4;
      quad(
        x,
        x + 0.25 + rand(i) * 0.7,
        z + 0.5 + rand(i + 5) * 1.6,
        z,
        `rgba(${rand(i + 9) > 0.5 ? "255,255,255" : "0,0,0"},${0.05 + 0.05 * rand(i + 3)})`,
      );
    }
    quad(-3.95, -3.78, 400, 0.9, "#c9c4b4");
    quad(3.78, 3.95, 400, 0.9, "#c9c4b4");
    for (let i = 0; i < 14; i++) {
      const z = i * 9 - (dist % 9) + 1;
      if (z > 0.9) quad(-0.09, 0.09, z + 3.6, z, "#f3c545");
    }

    // Lamps and marker posts, far to near.
    for (let i = 9; i >= 0; i--) {
      const z = i * 13 - (dist % 13) + 1.6;
      // A lamp behind the camera has a negative radius, which throws and stops the timeline.
      if (z < 0.8) continue;
      const fade = Math.min(1, 1.25 - z / 118);
      if (fade <= 0) continue;
      for (const side of [-1, 1]) {
        const x = side * 5.4;
        const w = Math.max(1, (f * 0.12) / z);
        g.fillStyle = `rgba(20,25,34,${fade})`;
        g.fillRect(px(x, z) - w / 2, py(6.4, z), w, py(0, z) - py(6.4, z));
        g.fillRect(
          Math.min(px(x, z), px(x - side * 1.6, z)),
          py(6.4, z),
          Math.abs((f * 1.6) / z),
          w * 0.8,
        );
        const [lx, ly] = [px(x - side * 1.6, z), py(6.3, z)];
        glow(lx, ly, (f * 2.6) / z, "255,190,110", 0.75 * fade);
        g.fillStyle = `rgba(255,238,205,${fade})`;
        g.beginPath();
        g.ellipse(lx, ly, (f * 0.26) / z, (f * 0.09) / z, 0, 0, 7);
        g.fill();
        g.save();
        g.translate(lx, py(0, z));
        g.scale(1, 0.2);
        glow(0, 0, (f * 3.4) / z, "255,190,110", 0.24 * fade);
        g.restore();
      }
    }

    // Mist drifting over the horizon, then the headlights.
    for (let i = 0; i < 7; i++) {
      const x = ((rand(i + 20) * 1.6 + s * 0.02 * (i % 2 ? 1 : -1) + 2) % 1.6) * W - W * 0.3;
      g.save();
      g.translate(x, hy + H * 0.02 * (rand(i + 60) - 0.3));
      g.scale(1, 0.16);
      glow(0, 0, W * 0.42, "150,168,200", 0.2);
      g.restore();
    }
    g.save();
    g.globalCompositeOperation = "screen";
    g.translate(W / 2, H * 1.02);
    g.scale(1, 0.75);
    glow(0, 0, W * 0.62, "255,236,200", 0.24);
    g.restore();
  };
};
