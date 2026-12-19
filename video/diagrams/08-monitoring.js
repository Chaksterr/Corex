// style: monoline
// From SLURM commands to Grafana: a script writes metrics every 15 s, node-exporter serves them, Prometheus pulls, Grafana draws.
animation({ step: 1.1, hold: 5 });
text(100, 110, 'from squeue to a live chart', { size: 48, color: C.dark });
const steps = [
  ['squeue\nsinfo · sshare', 'SLURM'],
  ['slurm-metrics.sh', 'systemd timer'],
  ['node-exporter', ':9100'],
  ['Prometheus', ':9090'],
  ['Grafana', ':3000'],
];
const W = 340, gap = 150, x0 = 70, y = 300, my = y + 95;
const bx = [];
steps.forEach(([t, s], i) => {
  step(t);
  const b = box(x0 + i * (W + gap), y, W, 190, {});
  text(b.cx, t.includes('\n') ? y + 70 : y + 75, t, { size: 30, color: C.purple, anchor: 'middle' });
  text(b.cx, y + 150, s, { size: 28, color: C.grey, anchor: 'middle' });
  bx.push(b);
  if (i === 1) {
    arrow([[bx[0].r + 10, my], [bx[1].x - 10, my]], { head: 'solid', label: 'reads' });
    text(bx[1].cx, y + 250, 'every 15 s', { size: 30, color: C.orange, anchor: 'middle' });
  }
  if (i === 2) arrow([[bx[1].r + 10, my], [bx[2].x - 10, my]], { head: 'solid', label: 'writes' });
  if (i === 3) arrow([[bx[3].x - 10, my], [bx[2].r + 10, my]], { head: 'solid', label: 'GET' });
  if (i === 4) arrow([[bx[3].r + 10, my], [bx[4].x - 10, my]], { head: 'solid', label: 'query' });
});
step('the metrics file');
record(100, 640, 1300, { title: 'slurm.prom', titleColor: C.dark, rowH: 80, headH: 95, size: 30, rows: [
  ['slurm_jobs{state="running"}', '4'],
  ['slurm_jobs{state="pending"}', '20'],
  ['slurm_cpus{state="allocated"}', '4'],
  ['slurm_account_jobs{account="lab-devops",state="running"}', '4'],
] });
note(1560, 920, 'one line per\nmetric, plain text', [1420, 920], { anchor: 'start', from: [1540, 920] });
note(1880, 700, 'refresh 5 s,\nno login', [bx[4].cx, y + 210], { anchor: 'start', from: [2070, 640] });
packet([[bx[3].cx, y - 45], [bx[2].cx, y - 45]], 'GET /metrics', { dur: 2.6, size: 22 });
traffic([[bx[2].r + 20, my + 40], [bx[3].x - 20, my + 40]], { count: 3, dur: 2.6, shape: 'arrow', color: C.blue });
pulse(bx[4].cx, y - 30, { color: C.green, r: 16 });
