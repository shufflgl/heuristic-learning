const params = new URLSearchParams(location.search);
const $ = id => document.getElementById(id);
const fmt = n => Math.round(n).toLocaleString('en-US');
const pct = n => (100 * n).toFixed(1) + '%';
const names = {
  1: 'Random', 2: 'Greedy', 25: 'Two-ply',
  26: 'Equal', 32: 'Weighted', 33: 'Final'
};
const ids = Object.keys(names).map(Number);
const notes = {
  1: 'Choose randomly among directions that change the board.',
  2: 'Choose the move with the highest immediate merge score.',
  25: 'Try every possible spawn and average the best next responses.',
  26: 'Split search effort evenly. Fewer empty cells allow deeper search.',
  32: 'Spend more effort on 2s, which account for 90% of spawns.',
  33: 'The final policy kept weighted search. Timeouts changed three games compared with the prototype.'
};
const metrics = {
  mean: 'Mean score', median: 'Median',
  maximum: 'High score', p95_ms: 'P95 latency'
};
const label = (id, text) => {
  $(id).title = text;
  $(id).setAttribute('aria-label', text);
};
function options(id, entries, value) {
  $(id).replaceChildren(...Object.entries(entries).map(([key, text]) => new Option(text, key)));
  $(id).value = value;
}
async function load(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(path);
  return response.json();
}
function showError(error) {
  console.error(error);
  $('error').hidden = false;
  $('error').textContent = 'Data unavailable. Please reload.';
}
const {trials, hash} = await load('results.json').catch(e => { showError(e); throw e });
const trial = id => trials.find(t => t.id === Number(id));
const episode = (id, seed) => trial(id).episodes.find(e => e.seed === Number(seed));
const bounded = (value, max) => Math.max(0, Math.min(max, Math.floor(Number(value) || 0)));
let selected = ids.includes(+params.get('trial')) ? +params.get('trial') : 33;
let seed = bounded(params.get('seed') ?? 44, 63);
let step = 0, game, timer, request = 0;
$('status').textContent = 'Policy frozen';
$('hash').textContent = 'SHA-256 · ' + hash;
options('metric', metrics, 'mean');
options('policy', names, selected);
options('seed', Object.fromEntries(trial(33).episodes.map(e =>
  [e.seed, 'Seed ' + e.seed])), seed);
label('prev', 'Previous move');
label('next', 'Next move');

// Plot only full development runs. Positions represent discrete milestones.
function chart() {
  const metric = $('metric').value;
  const time = metric === 'p95_ms';
  const value = id => trial(id).summary[metric];
  const pretty = v => time ? v.toFixed(3) + ' ms' : fmt(v);
  const summary = trial(selected).summary;
  $('value').textContent = pretty(value(selected));
  $('delta').className = time || selected <= 2 ? 'neutral' : '';
  $('delta').textContent = time ? '25 ms budget' :
    selected <= 2 ? 'Baseline' :
    '↗ ' + (value(selected) / value(2)).toFixed(2) + '× greedy';
  $('description').textContent = names[selected] + ' · 64 development games';
  $('note').textContent = notes[selected];
  const rate = trial(selected).episodes.filter(e => e.max_tile >= 2048).length / summary.games;
  $('stats').innerHTML = [
    ['Best score', fmt(summary.maximum)],
    ['Reached 2048', pct(rate)],
    ['P95 latency', summary.p95_ms.toFixed(2) + ' ms']
  ].map(([k,v]) => `<div><span>${k}</span><b>${v}</b></div>`).join('');

  const w = $('plot').clientWidth, h = $('plot').clientHeight;
  const compact = w < 460;
  const x0 = compact ? 33 : 48, x1 = w - (compact ? 20 : 34), y0 = h - 33;
  const stepSize = time ? 0.1 : 5000;
  const unit = Math.ceil(Math.max(...ids.map(value)) / (4 * stepSize)) * stepSize;
  const y = v => y0 - (y0 - 24) * v / (4 * unit);
  const axis = [0,1,2,3,4].map(i => `
    <path d="M${x0} ${y(unit*i)} H${x1}" stroke="#e3e5ef" stroke-dasharray="4 5"/>
    <text x="${x0-10}" y="${y(unit*i)+4}" text-anchor="end">${i ? time ? (unit*i).toFixed(1) : unit*i/1000+'k' : '0'}</text>`).join('');
  const points = ids.map((id,i) => [x0 + (x1-x0)*i/(ids.length-1), y(value(id))]);
  const path = 'M' + points.join(' L');
  const markers = points.map(([x, cy],i) => {
    const active = ids[i] === selected;
    return `${active ? `<circle cx="${x}" cy="${cy}" r="12" fill="#584be724"/>` : ''}
      <circle cx="${x}" cy="${cy}" r="${active?6:4.5}" fill="${active?'#584be7':'white'}" stroke="#584be7" stroke-width="2.5"/>
      <text class="${active?'current':''}" x="${x}" y="${h-7}" text-anchor="middle">${names[ids[i]]}</text>`;
  }).join('');
  $('plot').innerHTML = `<svg aria-hidden="true">
    <defs><linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#7362ff" stop-opacity=".25"/><stop offset="1" stop-color="#7665ff" stop-opacity=".03"/></linearGradient></defs>
    ${axis}<path d="${path} L${x1} ${y0} H${x0} Z" fill="url(#fade)"/>
    <path d="${path}" stroke="#584be7" stroke-width="3"/>${markers}</svg>`;
  points.forEach(([x], i) => {
    const button = document.createElement('button');
    button.style.left = x + 'px';
    button.title = names[ids[i]] + ' · ' + pretty(value(ids[i]));
    button.setAttribute('aria-label', button.title);
    button.setAttribute('aria-pressed', ids[i] === selected);
    button.onclick = () => select(ids[i],seed);
    $('plot').append(button);
  });
}
new ResizeObserver(chart).observe($('plot'));
$('metric').onchange = chart;

const palette = ['','#fcfcff','#e0e5ff','#c1c9ff','#9b9dfb','#807bec','#6558dd',
  '#5040c2','#392e9c','#29206e','#ffb450','#ff9050','#ff6b49','#ec4b41'];
const cells = Array.from({length:16}, () => $('board').appendChild(document.createElement('div')));
function render(pos) {
  step = bounded(pos, game.actions.length);
  const [score,...tiles] = game.frames[step];
  tiles.forEach((v,i) => {
    const el = cells[i];
    if (+el.textContent === v) return;
    el.textContent = v || '';
    el.className = v >= 1024 ? 'large' : '';
    el.style.setProperty('--tile', v ? palette[Math.log2(v)] || '#202545' : '');
    el.style.setProperty('--number', v >= 16 ? 'white' : '');
  });
  $('board').setAttribute('aria-label', tiles.join(', '));
  $('score').innerHTML = 'Score' + '<b>' + fmt(score) + '</b>';
  $('step').value = step;
  $('step').style.setProperty('--pct',100 * step / game.actions.length + '%');
  const incident = game.incidents.find(i => i.move === step);
  $('count').title = incident ? 'Timeout, using first legal move' : '';
  $('count').style.color = incident ? '#ba481b' : '';
  $('count').textContent = (incident ? '⚠ ' : '') + fmt(step) + ' / ' + fmt(game.actions.length);
  $('prev').disabled = step === 0;
  $('next').disabled = step === game.actions.length;
  if ($('next').disabled) pause();
}
function pause() {
  clearInterval(timer);
  timer = null;
  $('play').innerHTML = '<svg viewBox="0 0 20 20" class="solid"><path d="M5 2v16l13-8z"/></svg>';
  label('play', 'Play');
}
function play() {
  if (step === game.actions.length) render(0);
  $('play').innerHTML = '<svg viewBox="0 0 20 20" class="solid"><path d="M4 3h4v14H4zm8 0h4v14h-4z"/></svg>';
  label('play', 'Pause');
  // Four moves/second at 1×. Skip visual frames at high speeds, never change actions.
  const speed = parseInt($('speed').value);
  const start = performance.now(), from = step;
  timer = setInterval(() => render(from + (performance.now()-start)*speed/250), Math.max(25,250/speed));
}
$('play').onclick = () => timer ? pause() : play();
$('speed').onchange = () => { if (timer) { pause(); play() } };
$('step').oninput = () => { pause(); render($('step').value) };
$('prev').onclick = () => { pause(); render(step-1) };
$('next').onclick = () => { pause(); render(step+1) };
$('policy').onchange = () => select(+$('policy').value,seed);
$('seed').onchange = () => select(selected,+$('seed').value);
document.addEventListener('visibilitychange', () => { if(document.hidden) pause() });
async function select(id, key, start) {
  const ticket = ++request;
  pause();
  selected = id;
  seed = key;
  $('policy').value = id;
  $('seed').value = seed;
  $('track').inert = true;
  $('error').hidden = true;
  $('board').style.opacity = .4;
  chart();
  try {
    const data = await load(`replay/${id}-${seed}.json`);
    if (ticket !== request) return;
    game = data;
    $('step').max = game.actions.length;
    render(start ?? Math.floor(game.actions.length*.8));
    $('board').style.opacity = 1;
    $('track').inert = false;
    const url = new URL(location);
    url.searchParams.delete('lang');
    for (const [k,v] of Object.entries({trial:id,seed,step})) url.searchParams.set(k,v);
    history.replaceState(null,'',url);
  } catch (e) {
    if (ticket === request) showError(e);
  }
}

const panels = document.querySelectorAll('[data-panel]');
function tab(id) {
  for (const button of panels) {
    const active = button.dataset.panel === id;
    button.setAttribute('aria-pressed',active);
    $(button.dataset.panel).hidden = !active;
  }
}
panels.forEach(button => button.onclick = () => tab(button.dataset.panel));
tab('compare');
function jump(id, key, start) {
  select(id, key, start);
  $('player').scrollIntoView({block:'center'});
}
function compare() {
  const a = +$('first').value, b = +$('second').value;
  const diffs = Array.from({length:64}, (_,s) => episode(a,s).score - episode(b,s).score);
  const wins = diffs.filter(d => d>0).length, losses = diffs.filter(d => d<0).length;
  const max = Math.max(1,...diffs.map(Math.abs));
  const mean = trial(a).summary.mean - trial(b).summary.mean;
  const count = (n, word, suffix = 's') => n + ' ' + word + (n === 1 ? '' : suffix);
  const record = [count(wins, 'win'), count(64-wins-losses, 'tie'), count(losses, 'loss', 'es')];
  $('paired').textContent = record.join(' · ') + ' / Mean Δ\u00a0' + (mean>0?'+':'') + fmt(mean);
  $('explain').textContent = 'Seeds 0–63. Purple shows gains, orange shows losses. Pick a bar to replay.';
  $('bars').replaceChildren();
  function inspect(s) {
    $('bars').querySelector('.active')?.classList.remove('active');
    $('bars').children[s].classList.add('active');
    $('selection').textContent = 'Seed ' + s + '   ·   ' +
      [a,b].map(id => names[id]+' '+fmt(episode(id,s).score)).join('   /   ');
    const go = document.createElement('button');
    go.textContent = 'Replay ' + names[a] + ' ↗';
    go.onclick = () => jump(a,s,0);
    $('selection').append(go);
  }
  diffs.forEach((d,s) => {
    const button = document.createElement('button');
    button.style.setProperty('--height', 50*Math.abs(d)/max+'%');
    if (d<0) button.className='neg';
    if (!d) button.className='tie';
    button.title = 'Seed ' + s + ' · Δ ' + fmt(d);
    button.setAttribute('aria-label',button.title);
    button.onclick = button.onfocus = () => inspect(s);
    $('bars').append(button);
  });
  inspect(seed);
}
options('first',names,33);
options('second',names,26);
$('first').onchange = $('second').onchange = compare;
compare();

const source = 'https://github.com/shufflgl/heuristic-learning/blob/main/experiments/2048/trials/';
const headings = ['Trial','Games','Mean','Median','Best','P95 (ms)','Timeouts'];
document.querySelector('table').innerHTML = '<thead><tr>' + headings.map(h=>'<th>'+h+'</th>').join('') +
  '</tr></thead><tbody>' + trials.map(({id,name,summary:s}) => {
    const number = String(id).padStart(2,'0');
    return `<tr><td><a href="${source}${number}_${name}.json">${number} · ${name} ↗</a></td>` +
      [s.games,fmt(s.mean),fmt(s.median),fmt(s.maximum),s.p95_ms.toFixed(3),s.timeouts]
        .map(v=>'<td>'+v+'</td>').join('')+'</tr>';
  }).join('') + '</tbody>';
$('incident').querySelector('button').onclick = () => jump(33,58,1855);
select(selected,seed,params.get('step') ?? (selected===33 && seed===44 ? 7150 : undefined));
