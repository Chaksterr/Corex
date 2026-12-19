// Title: Corex, a SLURM cluster built from code.
animation({ step: 0.9, hold: 3.5 });
hand(1200, 330, 'Corex', { size: 210 });
step('subtitle');
hand(1200, 520, 'a SLURM HPC cluster, built entirely from code', { size: 58 });
step('three VMs');
const cs = [['slurm-master', P.fillYellow], ['slurm-node1', P.fillBlue], ['slurm-node2', P.fillBlue]].map(([n, f], i) => {
  const c = cube(560 + i * 480, 720, 330, 150, 42, { fill: f });
  mono(c.cx, c.cy, n, { size: 30 });
  return c;
});
step('linked');
const w1 = [[cs[0].r + 42, cs[0].cy], [cs[1].x - 4, cs[1].cy]], w2 = [[cs[1].r + 42, cs[1].cy], [cs[2].x - 4, cs[2].cy]];
wire(w1, { glow: true, width: 5 }); wire(w2, { glow: true, width: 5 });
loop(1230, 810, 930, 250, { color: P.loopGreen, start: -2.8 });
mono(1200, 1110, 'Vagrant · Ansible · SLURM · MPI · Open OnDemand · Grafana', { size: 32, color: P.grey });
traffic(w1, { count: 2, dur: 1.2 }); traffic(w2, { count: 2, dur: 1.2 });
