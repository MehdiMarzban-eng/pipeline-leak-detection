// Shared by the interactive page and the Node benchmark. All units are illustrative.
(function (root) {
  const stations = [0, 250, 500, 750, 1000];
  const ticks = Array.from({length: 120}, (_, i) => i);
  function generator(seed) {
    let state = seed >>> 0;
    return () => {
      state = (Math.imul(1664525, state) + 1013904223) >>> 0;
      return state / 4294967296;
    };
  }

  function simulate({position, drop, noise, seed, offline = -1}) {
    const random = generator(seed);
    const normal = () => Math.sqrt(-2 * Math.log(1 - random())) * Math.cos(2 * Math.PI * random());
    const onset = 30 + Math.floor(20 * random());
    const decay = 225 + 150 * random();
    const pump = 1 + random() * 3;
    const phase = random() * 6;
    return stations.map((station, i) => {
      const distance = Math.abs(station - position);
      const gain = 0.88 + 0.24 * random();
      const trace = ticks.map(t => {
        const demand = 0.6 * Math.sin(t / 11 + phase) - pump * Math.exp(-(((t - 69) / 9) ** 2));
        const elapsed = Math.max(0, t - onset - distance / 100);
        const loss = drop * Math.exp(-distance / decay) * (1 - Math.exp(-elapsed / 5));
        return 100 + gain * (demand - loss) + noise * normal();
      });
      return i === offline ? null : trace;
    });
  }

  function mean(a) {
    return a.reduce((s, v) => s + v, 0) / a.length;
  }
  function centered(a) {
    const m = mean(a);
    return a.map(v => v - m);
  }
  const dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0);

  function infer(traces) {
    const active = stations.filter((_, i) => traces[i]);
    if (active.length < 3) throw Error('At least three sensors are required');
    const changes = centered(traces.filter(Boolean).map(a => mean(a.slice(0, 25)) - mean(a.slice(-25))));
    let best = {score: -Infinity};
    for (let x = 0; x <= 1000; x += 10) {
      const shape = centered(active.map(s => Math.exp(-Math.abs(s - x) / 300)));
      const score = dot(changes, shape) / Math.sqrt(dot(shape, shape));
      if (score > best.score) best = {score, position: x};
    }
    return {score: best.score, estimate: best.score >= 1 ? best.position : null};
  }
  const engine = {simulate, infer, stations, ticks};
  if (typeof module !== 'undefined') module.exports = engine;
  else root.engine = engine;
})(globalThis);
