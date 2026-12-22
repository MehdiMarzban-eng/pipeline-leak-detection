const $ = id => document.getElementById(id);
const colors = ['#0c7381', '#b34f21', '#6b53b5', '#2562b0', '#237343'];
engine.stations.forEach((s, i) => $('offline').add(new Option('S' + (i+1) + ' · ' + s + ' m', i)));

function plot(traces) {
  const svg = $('chart');
  const width = Math.max(250, svg.clientWidth);
  const height = 188;
  const values = traces.flat().filter(v => v !== null);
  const low = Math.floor(Math.min(...values) / 5) * 5;
  const high = Math.ceil(Math.max(...values) / 5) * 5;
  const x = t => 34 + (width - 56) * t / 120;
  const y = p => 12 + (height - 40) * (high - p) / (high - low);
  svg.setAttribute('viewBox', '0 0 ' + width + ' ' + height);
  let marks = '<g fill="#526973" font-size="12">';
  for (let p = low; p <= high; p += 5) {
    marks += '<path d="M34 '+y(p)+' H'+(width-20)+'" stroke="#dce7e5"/>';
    marks += '<text x="0" y="'+(y(p)+4)+'">'+p+'</text>';
  }
  for (let t = 0; t <= 120; t += 30)
    marks += '<text text-anchor="middle" x="'+x(t)+'" y="182">'+t+' s</text>';
  traces.forEach((trace, i) => {
    if (!trace) return;
    const points = trace.map((v, t) => x(t)+','+y(v)).join(' ');
    marks += '<polyline points="'+points+'" fill="none" stroke="'+colors[i]+'" stroke-width="1.6"/>';
  });
  svg.innerHTML = marks + '</g>';
}

function update() {
  const position = +$('position').value, drop = +$('drop').value;
  const noise = +$('noise').value, offline = +$('offline').value;
  const traces = engine.simulate({position, drop, noise, offline, seed: 45});
  const {estimate} = engine.infer(traces);
  const alarm = estimate !== null;
  $('pos').textContent = drop ? position+' m' : 'Off';
  $('position').disabled = !drop;
  $('control').textContent = drop ? 'Try without a leak' : 'Restore leak';
  $('mag').textContent = drop;
  $('amp').textContent = noise;
  $('status').textContent = drop ? (alarm ? 'Detected' : 'Missed') : (alarm ? 'False alarm' : 'No alarm');
  $('estimate').textContent = alarm ? estimate+' m' : '—';
  $('error').textContent = drop && alarm ? Math.abs(estimate-position)+' m' : '—';
  $('pipe').innerHTML = engine.stations.map((s, i) =>
    '<span style="left:'+s/10+'%;color:'+(i===offline?'#758283':colors[i])+'"><i></i>S'+(i+1)+'</span>').join('') +
    (drop ? '<span class="truth" style="left:'+position/10+'%">◆</span>' : '') +
    (alarm ? '<span class="guess" style="left:'+estimate/10+'%">▲</span>' : '');
  $('legend').innerHTML = engine.stations.map((s,i) =>
    '<span style="color:'+colors[i]+'">'+(i===offline?'×':'━')+' S'+(i+1)+(i===offline?' off':'')+'</span>').join('');
  plot(traces);
}

let previous = 5;
$('control').onclick = () => {
  if (+$('drop').value) { previous = +$('drop').value; $('drop').value = 0; }
  else $('drop').value = previous;
  update();
};
$('reset').onclick = () => {
  document.querySelectorAll('input').forEach(input => input.value = input.defaultValue);
  $('offline').value = -1;
  update();
};
for (const id of ['position','drop','noise','offline']) $(id).oninput = update;
new ResizeObserver(update).observe($('chart'));
update();

const notes = {
  'Original': 'Unmodified recordings. The forest catches 31 leaks but triggers six false alarms.',
  '20 dB': 'White noise added to the original time series at a target signal-to-noise ratio of 20 dB.',
  '5 dB': 'Stronger white noise. Both neural models fall to 50% balanced accuracy.',
  'P1 offline': 'P1 features replaced by their average in the training fold.',
  'P2 offline': 'P2 features replaced by their average in the training fold.',
  '10 s gap': 'Both sensors go offline for 10 seconds starting at 15 s. Missing features use training averages.'
};
for (const key of Object.keys(notes)) $('condition').add(new Option(key, key));
function compare() {
  const key = $('condition').value;
  $('note').textContent = notes[key];
  $('table').innerHTML = '<table><thead><tr><th>Model</th><th>Leaks found</th><th>False alarms</th><th>Balanced accuracy</th></tr></thead><tbody>' +
    labResults.filter(r => r.condition === key).map(r =>
      '<tr><td>'+r.model+'</td><td>'+r.hits+'/32</td><td>'+r.false_alarms+'/8</td><td>'+
      (100*(r.hits/32 + r.correct_controls/8)/2).toFixed(1)+'%</td></tr>').join('') + '</tbody></table>';
}
$('condition').onchange = compare;
compare();
for (const id of ['simulation', 'experiment']) $(id).onclick = () => {
  $('sim').hidden = id !== 'simulation';
  $('lab').hidden = id !== 'experiment';
  for (const button of document.querySelectorAll('nav button'))
    button.setAttribute('aria-pressed', button.id === id);
};
