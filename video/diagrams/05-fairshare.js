// style: monoline
// Fair-share, measured on the cluster: lab-ai already used the CPUs, so ali (lab-devops) gets 5x the priority.
animation({ step: 1.2, hold: 5 });
text(100, 100, 'sprio: who goes first?', { size: 44, color: C.purple });
text(100, 165, "measured on Corex, after ahmed's job array ran", { size: 30, color: C.grey });
step('lab-ai');
const data = [['job 18 · ahmed', 2000, C.orange], ['job 24 · ahmed', 2000, C.orange], ['job 23 · ali', 10000, C.blue]];
const b = bars(200, 300, 1400, 760, { ymax: 11000, xlabel: 'pending jobs',
  bars: data.map(([label, value, color]) => ({ label, value, color })) });
step('legend');
text(1750, 380, 'lab-ai', { size: 36, color: C.orange });
text(1750, 430, 'RawUsage 439', { size: 30, color: C.grey });
text(1750, 560, 'lab-devops', { size: 36, color: C.blue });
text(1750, 610, 'RawUsage 0', { size: 30, color: C.grey });
step('verdict');
note(1700, 830, 'used nothing:\nruns first', [b.bars[2].r + 20, b.bars[2].y + 40], { anchor: 'start' });
pulse(b.bars[2].cx, b.bars[2].y - 70, { color: C.blue, r: 20 });
