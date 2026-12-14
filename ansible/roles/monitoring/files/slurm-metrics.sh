#!/bin/bash
# Reads SLURM (squeue, sinfo, sshare) and writes metrics for Prometheus.
# node-exporter publishes this file; a systemd timer runs the script every 15 s.
set -euo pipefail

OUT=/var/lib/prometheus/node-exporter/slurm.prom
TMP="$OUT.tmp"
TEAMS=$(sacctmgr -n -P list account format=account | grep -vx root || true)

{
  # Jobs by state
  echo "# TYPE slurm_jobs gauge"
  for s in running pending; do
    echo "slurm_jobs{state=\"$s\"} $(squeue -h -r -t "$s" | wc -l)"
  done

  # Jobs by team and by user
  echo "# TYPE slurm_account_jobs gauge"
  for t in $TEAMS; do
    for s in running pending; do
      echo "slurm_account_jobs{account=\"$t\",state=\"$s\"} $(squeue -h -r -t "$s" -A "$t" | wc -l)"
    done
  done
  echo "# TYPE slurm_user_jobs gauge"
  squeue -h -r -o "%u %T" | tr 'A-Z' 'a-z' | sort | uniq -c |
    awk '{printf "slurm_user_jobs{user=\"%s\",state=\"%s\"} %d\n", $2, $3, $1}'

  # Nodes by state
  echo "# TYPE slurm_nodes gauge"
  sinfo -h -N -o "%N %T" | sort -u |
    awk '{n[$2]++} END {for (s in n) printf "slurm_nodes{state=\"%s\"} %d\n", s, n[s]}'

  # CPUs: allocated / idle / other / total
  echo "# TYPE slurm_cpus gauge"
  sinfo -h -o "%C" | awk -F/ '{
    printf "slurm_cpus{state=\"allocated\"} %d\nslurm_cpus{state=\"idle\"} %d\n", $1, $2
    printf "slurm_cpus{state=\"other\"} %d\nslurm_cpus{state=\"total\"} %d\n", $3, $4}'

  # Past usage per team (what fair-share uses)
  echo "# TYPE slurm_account_usage gauge"
  sshare -h -P -a -o Account,User,RawUsage |
    awk -F'|' '$2 == "" { gsub(/ /, "", $1); if ($1 != "root") printf "slurm_account_usage{account=\"%s\"} %d\n", $1, $3 }'
} > "$TMP"

chmod 644 "$TMP"
mv "$TMP" "$OUT"
