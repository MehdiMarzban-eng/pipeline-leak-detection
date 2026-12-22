const {simulate, infer} = require('./docs/engine.js');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const sample = {position: 376, drop: 6, noise: 0.3, seed: 45};
const traces = simulate(sample);
assert.deepEqual(traces, simulate(sample));
assert.ok(Math.abs(infer(traces).estimate - sample.position) < 60);
assert.equal(infer(simulate({...sample, drop: 0, noise: 0})).estimate, null);
assert.deepEqual(simulate({...sample, offline: 2}), traces.map((a, i) => i === 2 ? null : a));
assert.throws(() => infer([null, null, null, traces[3], traces[4]]));
assert.equal(infer(traces.map(a => a.map(v => v + 25))).estimate, infer(traces).estimate);

const rows = ['drop,noise,offline,pairs,hits,false_alarms,median_error_m,p90_error_m,within_50m'];
for (const drop of [2, 5, 10]) {
  for (const noise of [0.3, 1, 2]) {
    for (const offline of [-1, 2]) {
      const errors = [];
      let falseAlarms = 0;
      for (let i = 0; i < 200; i++) {
        const config = {position: (i + 0.5) * 5, drop, noise, seed: 9001 + 7919 * i, offline};
        const {estimate} = infer(simulate(config));
        if (estimate !== null) errors.push(Math.abs(estimate - config.position));
        if (infer(simulate({...config, drop: 0})).estimate !== null) falseAlarms++;
      }
      errors.sort((a, b) => a - b);
      const quantile = p => errors[Math.ceil(errors.length * p) - 1] ?? '';
      rows.push([drop, noise, offline === -1 ? 'none' : 'S3', 200, errors.length,
                 falseAlarms, quantile(0.5), quantile(0.9), errors.filter(e => e <= 50).length].join(','));
    }
  }
}
fs.mkdirSync('results', {recursive: true});
fs.writeFileSync('results/synthetic.csv', rows.join('\n') + '\n');
console.log('Synthetic checks passed. Wrote', rows.length - 1, 'conditions.');
