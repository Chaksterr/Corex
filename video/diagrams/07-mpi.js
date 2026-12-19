// style: monoline
// mpi_pi, 1 billion slices, timed on Corex: 2 processes halve the time; 4 processes over two VMs barely help.
animation({ step: 1.2, hold: 5 });
text(100, 100, 'mpi_pi: 1 billion slices', { size: 44, color: C.purple });
text(100, 165, 'wall time measured on Corex, lower is better', { size: 30, color: C.grey });
step('1 process');
const data = [['1 proc · 1 node', 1.45, C.grey, '1.45 s'], ['2 procs · 1 node', 0.67, C.green, '0.67 s'], ['4 procs · 2 nodes', 0.63, C.blue, '0.63 s']];
const b = bars(200, 300, 1450, 760, { ymax: 1.7, xlabel: 'processes',
  bars: data.map(([label, value, color, display]) => ({ label, value, color, display })) });
step('speedup');
text(1800, 400, 'speedup', { size: 34, color: C.dark });
text(1800, 470, '2 procs: 2.2x', { size: 32, color: C.green });
text(1800, 530, '4 procs: 2.3x', { size: 32, color: C.blue });
step('why');
note(1780, 760, 'the 2 nodes are VMs\non one laptop: the\nnetwork eats the gain', [b.bars[2].r + 20, b.bars[2].y + 30], { anchor: 'start' });
