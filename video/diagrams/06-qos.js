// style: monoline
// QOS "limited": yassine's 5 jobs, only 2 may run at once, even with free CPUs. Measured on the cluster.
animation({ step: 1.1, hold: 5 });
text(100, 100, 'sbatch --array=1-5 job.sh', { size: 44, color: C.purple });
text(100, 165, 'yassine · QOS limited · MaxJobsPerUser = 2', { size: 30, color: C.grey });
const rows = ['15_1', '15_2', '15_3', '15_4', '15_5'];
const x0 = 420, y0 = 300, rh = 130;
step('cpus');
text(x0, y0 - 40, '4 CPUs in the cluster', { size: 30, color: C.grey });
for (let c = 0; c < 4; c++) box(x0 + 420 + c * 130, y0 - 75, 100, 60, { dash: c > 1, color: c < 2 ? C.green : C.grey, fill: c < 2 ? C.fillGreen : undefined, label: c < 2 ? 'busy' : 'free', size: 22, labelColor: c < 2 ? C.green : C.grey });
rows.forEach((r, i) => {
  if (i === 0 || i === 2) step(r);
  const y = y0 + 60 + i * rh;
  text(100, y + 40, r, { size: 36, color: C.purple });
  const run = i < 2;
  box(x0, y, run ? 1200 : 520, 80, { dash: !run, color: run ? C.green : C.orange, fill: run ? C.fillGreen : C.fillOrange,
    label: run ? 'R  running' : 'PD  waiting', size: 30, labelColor: run ? C.green : C.orange });
  if (!run) text(x0 + 560, y + 40, 'QOSMaxJobsPerUserLimit', { size: 30, color: C.orange });
});
step('note');
note(1960, 800, 'quota, not\nlack of CPUs', [1385, y0 + 60 + 2 * rh + 42], { anchor: 'start', from: [1950, 760] });
