#!/usr/bin/env python3
"""Join slides and real footage into one 1080p video with short crossfades."""
import subprocess, json, pathlib
V = pathlib.Path("/home/abid/Documents/Corex/video")
D, C = V / "diagrams/out", V / "clips"
seq = [
    D / "00-title.mp4", D / "01-architecture.mp4",
    D / "02-provisioning.mp4", C / "t-vagrant.mp4", C / "t-ansible.mp4",
    D / "03-job-flow.mp4", C / "t-basics.mp4",
    C / "t-qos.mp4", D / "06-qos.mp4", D / "05-fairshare.mp4",
    D / "04-ondemand.mp4", C / "ood.mp4",
    D / "08-monitoring.mp4", C / "grafana.mp4",
    C / "t-mpi.mp4", D / "07-mpi.mp4",
    D / "09-outro.mp4",
]
XF = 0.5
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))
ds = [dur(p) for p in seq]
args = ["ffmpeg", "-y", "-loglevel", "error"]
for p in seq: args += ["-i", str(p)]
f = []
for i in range(len(seq)):
    f.append(f"[{i}:v]scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:white,fps=30,format=yuv420p,setsar=1[v{i}]")
prev, t = "v0", ds[0]
for i in range(1, len(seq)):
    t -= XF
    out = f"x{i}"
    f.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={t:.3f}[{out}]")
    prev, t = out, t + ds[i]
args += ["-filter_complex", ";".join(f), "-map", f"[{prev}]", "-f", "lavfi", "-t", f"{t:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
# the silent track is input N; map it after filter
args = args[:args.index("-filter_complex")] + ["-f", "lavfi", "-t", f"{t:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
        "-filter_complex", ";".join(f), "-map", f"[{prev}]", "-map", f"{len(seq)}:a",
        "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
        "-movflags", "+faststart", "-shortest", str(V / "corex-demo.mp4")]
subprocess.run(args, check=True)
print(f"wrote {V/'corex-demo.mp4'}: {t:.1f}s, {len(seq)} parts")
for p, d in zip(seq, ds): print(f"  {d:6.1f}s  {p.name}")
