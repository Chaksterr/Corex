// One command builds everything: vagrant makes 3 VMs, Ansible runs 8 roles on them.
animation({ step: 1.1, hold: 5 });
hand(330, 110, 'one command,\nthe whole cluster', { size: 62 });
step('vagrant up');
const lap = laptop(110, 330, 0.55, { screen: P.fillBlue });
mono(lap.x + 105, lap.y + lap.h + 55, '$ vagrant up', { size: 30 });
step('three VMs');
const vms = [['slurm-master', '3 GB'], ['slurm-node1', '1.5 GB'], ['slurm-node2', '1.5 GB']].map(([n, r], i) => {
  const c = cube(900 + i * 480, 330, 360, 170, 45, { fill: i === 0 ? P.fillBlue : P.fillGrey });
  mono(c.cx, c.y + 70, n, { size: 30 });
  mono(c.cx, c.y + 120, `2 CPU · ${r}`, { size: 24, color: P.grey });
  return c;
});
const cab = [[lap.portRight[0] + 5, lap.portRight[1] - 20], [vms[0].x - 10, vms[0].cy + 30]];
cable(cab[0], cab[1], { waves: 1.5, amp: 16 });
hand(1620, 250, 'VirtualBox VMs', { size: 40, color: P.grey });
const roles = ['common', 'munge', 'nfs', 'slurm', 'accounting', 'mpi', 'monitoring', 'ondemand'];
const ctrlOnly = ['accounting', 'ondemand'];
let cells;
roles.forEach((r, i) => {
  if (i % 2 === 0) step('roles');
  const c = strip(150 + i * 262, 800, 150, [{ w: 262, label: r, size: 30, fill: ctrlOnly.includes(r) ? P.fillYellow : P.fillBlue }])[0];
  cells = cells || []; cells.push(c);
});
step('the playbook');
const all = brace(cells[0].x + 6, cells[7].r - 6, 760, { dir: 'up', depth: 40 });
hand(all[0], all[1] - 55, 'ansible-playbook site.yml: 8 roles, one per tag', { size: 44 });
box(150, 1100, 64, 42, { fill: P.fillBlue, sw: 3 }); mono(235, 1121, 'on all 3 VMs', { size: 26, anchor: 'start' });
box(150, 1170, 64, 42, { fill: P.fillYellow, sw: 3 }); mono(235, 1191, 'on slurm-master only', { size: 26, anchor: 'start' });
step('idempotent');
const note = cloud(1900, 1150, 520, 170, 'run it again:\nchanged=0', { size: 34 });
pointer(note, [cells[7].cx, cells[7].b + 12]);
packet([[cells[0].x + 40, 1000], [cells[6].r, 1000]], 'site.yml', { dur: 4, curve: false });
