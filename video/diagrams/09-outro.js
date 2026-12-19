// Outro: everything shown came from one vagrant up.
animation({ step: 0.8, hold: 4 });
hand(1200, 200, 'all of it from one command', { size: 84 });
step('cmd');
const b = box(850, 300, 700, 110, { fill: P.fillBlue });
mono(1200, 357, '$ vagrant up', { size: 44 });
const items = [['SLURM scheduling', P.fillYellow], ['accounting + history', P.fillGrey], ['fair-share + QOS', P.fillGrey],
  ['MPI on 2 nodes', P.fillGrey], ['web portal', P.fillCyan], ['live Grafana', P.fillGreen]];
items.forEach(([t, f], i) => {
  if (i % 2 === 0) step('items');
  const x = 300 + (i % 3) * 620, y = 560 + Math.floor(i / 3) * 200;
  box(x, y, 540, 120, { label: t, size: 32, fill: f });
});
step('wires');
const fan = [0, 1, 2].map((i) => [[1200 + (i - 1) * 60, 418], [570 + i * 620, 550]]);
fan.forEach((p) => wire(p, { width: 3.6 }));
fan.forEach((p) => traffic(p, { count: 2, dur: 1.4 }));
hand(1200, 1150, 'Corex · Vagrant + Ansible, 3 VMs, 8 roles', { size: 46, color: P.grey });
